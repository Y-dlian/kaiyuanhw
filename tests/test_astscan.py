from pathlib import Path

from reposift.astscan import classify_role, scan_repository, scan_source


def test_cyclomatic_complexity_of_decisions() -> None:
    source = """
def classify(x, items):
    if x and items:
        for item in items:
            if item > 0:
                return item
    return 0
"""
    info, functions, error = scan_source(source, "module.py")
    assert error is None
    assert len(functions) == 1
    # base 1 + if + and + for + if
    assert functions[0].complexity == 5
    assert info.cyclomatic == 5
    assert info.complexity_max == 5


def test_nested_function_is_separate() -> None:
    source = """
def outer(flag):
    if flag:
        def inner(value):
            if value:
                return 1
            return 0
        return inner(1)
    return 0
"""
    info, functions, _ = scan_source(source, "nested.py")
    by_name = {item.name: item for item in functions}
    assert by_name["outer"].complexity == 2
    assert by_name["inner"].complexity == 2
    assert by_name["inner"].nested is True
    assert info.nested_functions == 1
    assert info.cyclomatic == 3


def test_classes_and_methods_are_counted() -> None:
    source = """
class Worker:
    def run(self, retries):
        while retries:
            retries -= 1
        return retries
"""
    info, functions, _ = scan_source(source, "worker.py")
    assert info.classes == 1
    assert info.functions == 1
    assert functions[0].qualname == "Worker.run"
    assert info.cyclomatic == 2


def test_parse_error_is_reported_not_raised() -> None:
    info, functions, error = scan_source("def broken(:\n", "broken.py")
    assert functions == []
    assert error is not None
    assert info.parse_error is not None
    assert info.cyclomatic == 1


def test_role_classification() -> None:
    assert classify_role("src/pkg/module.py") == "source"
    assert classify_role("tests/test_module.py") == "test"
    assert classify_role("docs/conf.py") == "docs"
    assert classify_role("AUTHORS.rst") == "docs"
    assert classify_role("requirements.txt") == "build"
    assert classify_role("scripts/check.py") == "script"
    assert classify_role("setup.py") == "build"


def test_scan_repository_skips_environment_directories(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "ok.py").write_text("def f():\n    return 1\n", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text("def f():\n    return 2\n", encoding="utf-8")

    files, functions = scan_repository(tmp_path)
    assert [item.path for item in files] == ["src/ok.py"]
    assert [item.name for item in functions] == ["f"]

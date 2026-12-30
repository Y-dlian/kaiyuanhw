"""Static analysis of Python files with the standard :mod:`ast` module.

The scanner computes a McCabe-style cyclomatic complexity for every function
and for each file.  Python's ``ast`` is used instead of a parser with a C
extension so that the analyzer also works on machines where the target project
is not installed.  The implementation counts decision points, which is the
usual practical variant of cyclomatic complexity.
"""

from __future__ import annotations

import ast
import os
from pathlib import Path, PurePosixPath

from .models import FileInfo, FunctionInfo

_SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    "node_modules",
    "build",
    "dist",
    "site-packages",
}


class _Complexity(ast.NodeVisitor):
    """Count decision points while ignoring nested function bodies."""

    def __init__(self) -> None:
        self.score = 1

    # --- branches -----------------------------------------------------
    def visit_If(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    def visit_IfExp(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    def visit_For(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    visit_AsyncFor = visit_For

    def visit_While(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    def visit_Assert(self, node: ast.AST) -> None:
        self.score += 1
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp) -> None:
        self.score += max(0, len(node.values) - 1)
        self.generic_visit(node)

    def visit_comprehension(self, node: ast.comprehension) -> None:
        # One decision for the "for" clause plus one per "if" clause.
        self.score += 1 + len(node.ifs)
        self.generic_visit(node)

    def visit_Match(self, node: ast.Match) -> None:
        self.score += len(node.cases)
        self.generic_visit(node)

    # --- nested definitions are analyzed separately -------------------
    def visit_FunctionDef(self, node: ast.AST) -> None:
        return

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Lambda(self, node: ast.AST) -> None:
        return


def _function_complexity(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    visitor = _Complexity()
    for statement in node.body:
        visitor.visit(statement)
    return visitor.score


def _module_complexity(tree: ast.Module) -> int:
    visitor = _Complexity()
    for statement in tree.body:
        visitor.visit(statement)
    return visitor.score


class _Collector(ast.NodeVisitor):
    """Collect functions (including methods and nested functions)."""

    def __init__(self) -> None:
        self.class_stack: list[str] = []
        self.function_stack: list[str] = []
        self.functions: list[FunctionInfo] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.class_stack.append(node.name)
        self.generic_visit(node)
        self.class_stack.pop()

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._record(node)
        self.function_stack.append(node.name)
        self.generic_visit(node)
        self.function_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._record(node)
        self.function_stack.append(node.name)
        self.generic_visit(node)
        self.function_stack.pop()

    def visit_Lambda(self, node: ast.Lambda) -> None:
        # Lambdas are expressions, not named functions, and are not part of the
        # function table.  Their decisions are still counted by the enclosing
        # function visitor.
        return

    def _record(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        qualname = ".".join([*self.class_stack, *self.function_stack, node.name])
        self.functions.append(
            FunctionInfo(
                path="",
                name=node.name,
                qualname=qualname,
                lineno=node.lineno,
                end_lineno=getattr(node, "end_lineno", node.lineno) or node.lineno,
                complexity=_function_complexity(node),
                nested=bool(self.function_stack),
            )
        )


def classify_role(path: str) -> str:
    """Classify a repository-relative path into a coarse role."""

    parts = PurePosixPath(path).parts
    lowered = {part.lower() for part in parts[:-1]}
    if "tests" in lowered or "test" in lowered or "testing" in lowered:
        return "test"
    if "docs" in lowered or "doc" in lowered:
        return "docs"
    if "examples" in lowered or "example" in lowered or "samples" in lowered:
        return "example"
    if "scripts" in lowered or "tools" in lowered:
        return "script"
    if parts and parts[-1].lower() in {"setup.py", "build.py"}:
        return "build"
    if parts:
        suffix = PurePosixPath(path).suffix.lower()
        if suffix in {".rst", ".md"}:
            return "docs"
        if suffix == ".txt" and "requirement" in parts[-1].lower():
            return "build"
    return "source"


def _line_counts(source: str) -> tuple[int, int]:
    lines = source.splitlines()
    loc = len(lines)
    sloc = sum(1 for line in lines if line.strip() and not line.lstrip().startswith("#"))
    return loc, sloc


def scan_source(
    source: str, path: str
) -> tuple[FileInfo, list[FunctionInfo], str | None]:
    """Parse one source string and return file metrics and functions."""

    loc, sloc = _line_counts(source)
    try:
        tree = ast.parse(source, filename=path)
    except (SyntaxError, ValueError) as exc:
        return (
            FileInfo(
                path=path,
                role=classify_role(path),
                loc=loc,
                sloc=sloc,
                classes=0,
                functions=0,
                nested_functions=0,
                cyclomatic=1,
                complexity_avg=0.0,
                complexity_max=0,
                parse_error=f"{type(exc).__name__}: {exc}",
            ),
            [],
            f"{type(exc).__name__}: {exc}",
        )

    collector = _Collector()
    collector.visit(tree)
    for function in collector.functions:
        function.path = path

    top_level = [f for f in collector.functions if not f.nested]
    total_complexity = _module_complexity(tree) + sum(
        f.complexity - 1 for f in collector.functions
    )
    complexities = [f.complexity for f in collector.functions]
    classes = sum(1 for node in ast.walk(tree) if isinstance(node, ast.ClassDef))
    info = FileInfo(
        path=path,
        role=classify_role(path),
        loc=loc,
        sloc=sloc,
        classes=classes,
        functions=len(collector.functions),
        nested_functions=len(collector.functions) - len(top_level),
        cyclomatic=total_complexity,
        complexity_avg=(sum(complexities) / len(complexities)) if complexities else 0.0,
        complexity_max=max(complexities, default=0),
    )
    return info, collector.functions, None


def iter_python_files(root: str | Path) -> list[Path]:
    """Find Python files while pruning dependency and cache directories."""

    root_path = Path(root)
    found: list[Path] = []
    for current, dirnames, filenames in os.walk(root_path):
        dirnames[:] = sorted(
            name for name in dirnames if name.lower() not in _SKIP_DIRS
        )
        for filename in sorted(filenames):
            if filename.endswith(".py"):
                found.append(Path(current) / filename)
    return found


def scan_repository(root: str | Path) -> tuple[list[FileInfo], list[FunctionInfo]]:
    """Scan every Python file below ``root``."""

    root_path = Path(root).resolve()
    files: list[FileInfo] = []
    functions: list[FunctionInfo] = []
    for path in iter_python_files(root_path):
        relative = path.relative_to(root_path).as_posix()
        try:
            source = path.read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            files.append(
                FileInfo(
                    path=relative,
                    role=classify_role(relative),
                    loc=0,
                    sloc=0,
                    classes=0,
                    functions=0,
                    nested_functions=0,
                    cyclomatic=1,
                    complexity_avg=0.0,
                    complexity_max=0,
                    parse_error=f"OSError: {exc}",
                )
            )
            continue
        info, file_functions, _ = scan_source(source, relative)
        files.append(info)
        functions.extend(file_functions)
    files.sort(key=lambda item: item.path)
    functions.sort(key=lambda item: (-item.complexity, item.path, item.lineno))
    return files, functions

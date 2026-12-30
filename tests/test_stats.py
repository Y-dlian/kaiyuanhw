import pytest

from reposift.stats import (
    average_ranks,
    effective_contributors,
    gini,
    mean,
    median,
    partial_spearman,
    percentile_ranks,
    permutation_test_partial_spearman,
    permutation_test_spearman,
    quantile,
    safe_ratio,
    shannon_entropy,
    spearman,
    top_k_share,
)


def test_safe_ratio() -> None:
    assert safe_ratio(1, 2) == 0.5
    assert safe_ratio(1, 0) == 0.0
    assert safe_ratio(1, 0, default=-1) == -1


def test_descriptive_statistics() -> None:
    values = [1, 2, 3, 4]
    assert mean(values) == 2.5
    assert median(values) == 2.5
    assert quantile(values, 0.5) == 2.5
    assert quantile([1, 2, 3, 4], 0.25) == 1.75


def test_gini_and_top_k() -> None:
    assert gini([1, 1]) == 0
    assert gini([0, 1]) == pytest.approx(0.5)
    assert gini([]) == 0
    assert top_k_share([1, 2, 3], 1) == pytest.approx(0.5)


def test_entropy_and_effective_contributors() -> None:
    assert shannon_entropy([1, 1]) == pytest.approx(1.0)
    assert effective_contributors([1, 1]) == pytest.approx(2.0)


def test_average_ranks_with_ties() -> None:
    assert average_ranks([1, 2, 2, 3]) == [1.0, 2.5, 2.5, 4.0]


def test_percentile_ranks() -> None:
    assert percentile_ranks([1, 2, 2, 3]) == [0.0, 50.0, 50.0, 100.0]
    assert percentile_ranks([7]) == [50.0]
    assert percentile_ranks([]) == []


def test_spearman_perfect_and_constant() -> None:
    assert spearman([1, 2, 3, 4], [4, 3, 2, 1]) == pytest.approx(-1.0)
    assert spearman([1, 2, 3, 4], [1, 2, 3, 4]) == pytest.approx(1.0)
    assert spearman([1, 1, 1], [3, 2, 1]) == 0.0


def test_permutation_test_spearman() -> None:
    first = [1, 2, 3, 4, 5, 6]
    second = [1, 2, 3, 4, 5, 6]
    p_value = permutation_test_spearman(first, second, iterations=500, seed=1)
    assert 0.0 <= p_value <= 1.0
    assert p_value < 0.1
    assert permutation_test_spearman([1, 2], [2, 1]) == 1.0


def test_partial_spearman_and_permutation() -> None:
    first = [1, 2, 3, 4, 5, 6]
    second = [1, 2, 3, 4, 5, 6]
    control = [1, 2, 3, 4, 5, 6]
    assert abs(partial_spearman(first, second, control)) < 1e-9
    p_value = permutation_test_partial_spearman(
        first, second, control, iterations=200, seed=2
    )
    assert 0.0 <= p_value <= 1.0
    assert permutation_test_partial_spearman([1, 2], [2, 1], [1, 2]) == 1.0

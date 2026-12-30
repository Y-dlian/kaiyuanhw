"""Dependency-free statistical helpers used by the analysis pipeline."""

from __future__ import annotations

import math
import random
from collections.abc import Sequence


def safe_ratio(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Divide while making the zero-denominator case explicit."""

    if denominator == 0:
        return default
    return numerator / denominator


def mean(values: Sequence[float]) -> float:
    return sum(values) / len(values) if values else 0.0


def median(values: Sequence[float]) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return float(ordered[middle])
    return (ordered[middle - 1] + ordered[middle]) / 2.0


def quantile(values: Sequence[float], probability: float) -> float:
    """Linearly interpolated sample quantile (the common type-7 definition)."""

    if not values:
        return 0.0
    if not 0 <= probability <= 1:
        raise ValueError("probability must be in [0, 1]")
    ordered = sorted(values)
    if len(ordered) == 1:
        return float(ordered[0])
    position = (len(ordered) - 1) * probability
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return float(ordered[lower])
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def gini(values: Sequence[float]) -> float:
    """Gini coefficient of a non-negative distribution.

    Returns 0 for an empty distribution or a distribution whose total is zero.
    """

    clean = [max(0.0, float(value)) for value in values]
    total = sum(clean)
    if not clean or total == 0:
        return 0.0
    ordered = sorted(clean)
    weighted = sum((index + 1) * value for index, value in enumerate(ordered))
    n = len(ordered)
    return (2 * weighted - (n + 1) * total) / (n * total)


def top_k_share(values: Sequence[float], k: int) -> float:
    total = sum(values)
    if total == 0:
        return 0.0
    return sum(sorted(values, reverse=True)[:k]) / total


def shannon_entropy(values: Sequence[float]) -> float:
    """Shannon entropy of a count distribution in bits."""

    total = sum(values)
    if total == 0:
        return 0.0
    entropy = 0.0
    for value in values:
        if value <= 0:
            continue
        probability = value / total
        entropy -= probability * math.log2(probability)
    return entropy


def effective_contributors(values: Sequence[float]) -> float:
    """Exponential of Shannon entropy, a diversity measure (Hill number q=1)."""

    return 2 ** shannon_entropy(values) if values else 0.0


def average_ranks(values: Sequence[float]) -> list[float]:
    """Ranks with average ties, 1-based."""

    indexed = sorted(enumerate(values), key=lambda pair: pair[1])
    ranks = [0.0] * len(values)
    position = 0
    while position < len(indexed):
        end = position
        while end + 1 < len(indexed) and indexed[end + 1][1] == indexed[position][1]:
            end += 1
        average = (position + end) / 2.0 + 1.0
        for offset in range(position, end + 1):
            ranks[indexed[offset][0]] = average
        position = end + 1
    return ranks


def percentile_ranks(values: Sequence[float]) -> list[float]:
    """Map values to [0, 100] using average ranks; 50 for a singleton."""

    if not values:
        return []
    if len(values) == 1:
        return [50.0]
    ranks = average_ranks(values)
    return [(rank - 1) / (len(values) - 1) * 100.0 for rank in ranks]


def pearson(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right):
        raise ValueError("inputs must have the same length")
    if len(left) < 2:
        return 0.0
    left_mean = mean(left)
    right_mean = mean(right)
    numerator = sum(
        (x - left_mean) * (y - right_mean) for x, y in zip(left, right)
    )
    left_norm = math.sqrt(sum((x - left_mean) ** 2 for x in left))
    right_norm = math.sqrt(sum((y - right_mean) ** 2 for y in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return numerator / (left_norm * right_norm)


def spearman(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right):
        raise ValueError("inputs must have the same length")
    if len(left) < 2:
        return 0.0
    return pearson(average_ranks(left), average_ranks(right))


def _residuals(values: Sequence[float], control: Sequence[float]) -> list[float]:
    """Residuals of a simple OLS fit of ``values`` on ``control``."""

    if len(values) != len(control):
        raise ValueError("inputs must have the same length")
    if len(values) < 2:
        return [0.0 for _ in values]
    x_mean = mean(control)
    y_mean = mean(values)
    denominator = sum((x - x_mean) ** 2 for x in control)
    if denominator == 0:
        return [0.0 for _ in values]
    slope = sum(
        (x - x_mean) * (y - y_mean) for x, y in zip(control, values)
    ) / denominator
    return [y - y_mean - slope * (x - x_mean) for x, y in zip(control, values)]


def partial_spearman(
    left: Sequence[float], right: Sequence[float], control: Sequence[float]
) -> float:
    """Rank partial correlation controlling one variable.

    All three variables are rank-transformed, then the ranks of ``left`` and
    ``right`` are residualised on the ranks of ``control``.  The correlation
    of the two residual vectors is the partial Spearman coefficient.
    """

    if not (len(left) == len(right) == len(control)):
        raise ValueError("inputs must have the same length")
    if len(left) < 3:
        return 0.0
    left_ranks = average_ranks(left)
    right_ranks = average_ranks(right)
    control_ranks = average_ranks(control)
    return pearson(
        _residuals(left_ranks, control_ranks),
        _residuals(right_ranks, control_ranks),
    )


def permutation_test_partial_spearman(
    left: Sequence[float],
    right: Sequence[float],
    control: Sequence[float],
    *,
    iterations: int = 5000,
    seed: int = 20261230,
) -> float:
    """Two-sided permutation p-value for a partial Spearman coefficient."""

    if not (len(left) == len(right) == len(control)):
        raise ValueError("inputs must have the same length")
    if len(left) < 4:
        return 1.0
    observed = abs(partial_spearman(left, right, control))
    left_ranks = average_ranks(left)
    right_ranks = average_ranks(right)
    control_ranks = average_ranks(control)
    left_residuals = _residuals(left_ranks, control_ranks)
    rng = random.Random(seed)
    extreme = 0
    for _ in range(max(1, iterations)):
        shuffled = right_ranks[:]
        rng.shuffle(shuffled)
        candidate = abs(pearson(left_residuals, _residuals(shuffled, control_ranks)))
        if candidate >= observed - 1e-12:
            extreme += 1
    return (extreme + 1) / (iterations + 1)


def permutation_test_spearman(
    left: Sequence[float],
    right: Sequence[float],
    *,
    iterations: int = 5000,
    seed: int = 20261230,
) -> float:
    """Two-sided permutation p-value for Spearman's rho.

    The ranks of the two variables are fixed and the right-hand ranks are
    shuffled.  This avoids a normal approximation, which is helpful because
    file-level samples are usually small.
    """

    if len(left) != len(right):
        raise ValueError("inputs must have the same length")
    if len(left) < 3:
        return 1.0
    rho_observed = abs(spearman(left, right))
    left_ranks = average_ranks(left)
    right_ranks = average_ranks(right)
    rng = random.Random(seed)
    extreme = 0
    for _ in range(max(1, iterations)):
        shuffled = right_ranks[:]
        rng.shuffle(shuffled)
        if abs(pearson(left_ranks, shuffled)) >= rho_observed - 1e-12:
            extreme += 1
    return (extreme + 1) / (iterations + 1)

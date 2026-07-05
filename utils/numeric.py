"""Shared numeric operations with explicit missing-data behavior."""

import math

import pandas as pd


def is_finite_number(value: object) -> bool:
    """Return True for real scalar numbers that are safe for calculations."""

    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(value)
    )


def to_float_or_none(value: object) -> float | None:
    """Return a float for interpretable scalar numeric values."""

    if isinstance(value, bool):
        return None

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        return None

    try:
        numeric_value = float(value)
    except (TypeError, ValueError):
        return None

    return numeric_value if math.isfinite(numeric_value) else None


def subtract_or_none(
    left: object,
    right: object,
) -> float | None:
    """Subtract two nullable scalar values."""

    left_value = to_float_or_none(left)
    right_value = to_float_or_none(right)
    if left_value is None or right_value is None:
        return None

    return left_value - right_value


def absolute_or_none(value: object) -> float | None:
    """Return the absolute value of a nullable scalar number."""

    numeric_value = to_float_or_none(value)
    if numeric_value is None:
        return None

    return abs(numeric_value)


def divide_or_none(
    numerator: object,
    denominator: object,
) -> float | None:
    """Divide two nullable scalar values and reject zero denominators."""

    numerator_value = to_float_or_none(numerator)
    denominator_value = to_float_or_none(denominator)
    if numerator_value is None or denominator_value is None:
        return None
    if denominator_value == 0:
        return None

    return numerator_value / denominator_value


def weighted_average_or_none(
    values: dict[str, float],
    weights: dict[str, float],
) -> float | None:
    """Calculate a weighted average for values with matching weights."""

    weighted_sum = 0.0
    total_weight = 0.0

    for name, value in values.items():
        weight = weights.get(name)
        if weight is None:
            continue

        weighted_sum += value * weight
        total_weight += weight

    if total_weight == 0:
        return None

    return weighted_sum / total_weight

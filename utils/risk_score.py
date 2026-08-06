"""Shared helpers for 0-100 risk score calculations."""

from utils.numeric import is_finite_number, to_float_or_none


def clip_score(value: float) -> float:
    return max(0.0, min(value, 100.0))


def classify_risk_score(score: float | None) -> str:
    if score is None:
        return "Unavailable"

    if score < 20:
        return "Very low risk"

    if score < 40:
        return "Low"

    if score < 60:
        return "Moderate risk"

    if score < 80:
        return "High risk"

    return "Very high risk"


def score_higher_value_is_safer(
    value: float | None,
    strong: float,
    weak: float,
) -> float | None:
    if not is_finite_number(value):
        return None

    if value >= strong:
        return 0.0

    if value <= weak:
        return 100.0

    denominator = strong - weak
    if denominator == 0:
        return None

    return clip_score(100.0 * (strong - value) / denominator)


def score_lower_value_is_safer(
    value: float | None,
    strong: float,
    weak: float,
) -> float | None:
    if not is_finite_number(value):
        return None

    if value <= strong:
        return 0.0

    if value >= weak:
        return 100.0

    denominator = weak - strong
    if denominator == 0:
        return None

    return clip_score(100.0 * (value - strong) / denominator)


def score_higher_value_is_riskier(
    value: object,
    low: float,
    high: float,
) -> float | None:
    numeric_value = to_float_or_none(value)

    if numeric_value is None:
        return None

    denominator = high - low
    if denominator == 0:
        return None

    return clip_score((numeric_value - low) / denominator * 100.0)


def score_lower_value_is_riskier(
    value: object,
    low: float,
    high: float,
) -> float | None:
    numeric_value = to_float_or_none(value)

    if numeric_value is None:
        return None

    denominator = high - low
    if denominator == 0:
        return None

    return clip_score((high - numeric_value) / denominator * 100.0)

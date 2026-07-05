"""Company financial risk scoring from adjusted snapshot metrics."""

from typing import Any

from data_models.company_sector import (
    COMPANY_SECTORS_BY_NAME,
    DEFAULT_COMPANY_SECTOR,
)
from data_models.risk_metric import RISK_METRIC_CONFIGS, MetricRiskConfig
from utils.numeric import is_finite_number, weighted_average_or_none


def _clip_score(value: float) -> float:
    return max(0.0, min(value, 100.0))


def _score_higher_is_better(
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

    return _clip_score(100.0 * (strong - value) / (strong - weak))


def _score_lower_is_better(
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

    return _clip_score(100.0 * (value - strong) / (weak - strong))


def _calculate_metric_risk_score(
    value: float | None,
    config: MetricRiskConfig,
) -> float | None:
    if config.direction == "higher_is_better":
        return _score_higher_is_better(
            value=value,
            strong=config.strong,
            weak=config.weak,
        )

    return _score_lower_is_better(
        value=value,
        strong=config.strong,
        weak=config.weak,
    )


def _build_metric_contributions(
    metrics: dict[str, float | None],
    metric_configs: dict[str, MetricRiskConfig] = RISK_METRIC_CONFIGS,
) -> dict[str, dict[str, Any]]:
    metric_contributions = {}

    for metric_name, config in metric_configs.items():
        value = metrics.get(metric_name)
        risk_score = _calculate_metric_risk_score(
            value=value,
            config=config,
        )

        metric_contributions[metric_name] = {
            "metric": metric_name,
            "value": value,
            "category": config.category,
            "risk_score": risk_score,
            "available": risk_score is not None,
            "direction": config.direction,
            "strong_threshold": config.strong,
            "weak_threshold": config.weak,
            "metric_weight": config.metric_weight,
            "confidence_weight": config.confidence_weight,
        }

    return metric_contributions


def _adjust_weights_for_available_items(
    weights: dict[str, float],
    available_items: set[str],
) -> dict[str, float]:
    present_weights = {
        name: weight
        for name, weight in weights.items()
        if name in available_items
    }

    if not present_weights:
        return {}

    missing_weight = sum(weights.values()) - sum(present_weights.values())
    added_weight = missing_weight / len(present_weights)

    adjusted_weights = {
        name: weight + added_weight
        for name, weight in present_weights.items()
    }

    total_weight = sum(adjusted_weights.values())
    if total_weight == 0:
        return {}

    return {
        name: weight / total_weight
        for name, weight in adjusted_weights.items()
    }


def _calculate_category_scores(
    metric_contributions: dict[str, dict[str, Any]],
) -> dict[str, dict[str, Any]]:
    category_names = {
        contribution["category"]
        for contribution in metric_contributions.values()
    }
    category_scores = {}

    for category_name in sorted(category_names):
        category_metrics = {
            metric_name: contribution
            for metric_name, contribution in metric_contributions.items()
            if contribution["category"] == category_name
        }
        metric_weights = {
            metric_name: contribution["metric_weight"]
            for metric_name, contribution in category_metrics.items()
        }
        available_metrics = {
            metric_name
            for metric_name, contribution in category_metrics.items()
            if contribution["available"]
        }
        adjusted_metric_weights = _adjust_weights_for_available_items(
            weights=metric_weights,
            available_items=available_metrics,
        )
        available_scores = {
            metric_name: contribution["risk_score"]
            for metric_name, contribution in category_metrics.items()
            if contribution["available"]
        }
        score = weighted_average_or_none(
            values=available_scores,
            weights=adjusted_metric_weights,
        )

        category_scores[category_name] = {
            "score": score,
            "available": score is not None,
            "metrics_used": sorted(available_metrics),
            "metrics_missing": sorted(set(category_metrics) - available_metrics),
            "adjusted_metric_weights": adjusted_metric_weights,
        }

    return category_scores


def _get_sector_category_weights(sector: str) -> dict[str, float]:
    resolved_sector = _resolve_sector(sector=sector)
    sector_config = COMPANY_SECTORS_BY_NAME[resolved_sector]

    return sector_config["risk_category_weights"]


def _resolve_sector(sector: str) -> str:
    if sector in COMPANY_SECTORS_BY_NAME:
        return sector

    return DEFAULT_COMPANY_SECTOR


def _adjust_category_weights(
    sector_category_weights: dict[str, float],
    category_scores: dict[str, dict[str, Any]],
) -> dict[str, float]:
    available_categories = {
        category_name
        for category_name, category_result in category_scores.items()
        if category_result["available"]
    }

    return _adjust_weights_for_available_items(
        weights=sector_category_weights,
        available_items=available_categories,
    )


def _calculate_confidence_score(
    metric_contributions: dict[str, dict[str, Any]],
) -> float:
    total_weight = sum(
        contribution["confidence_weight"]
        for contribution in metric_contributions.values()
    )

    if total_weight == 0:
        return 0.0

    available_weight = sum(
        contribution["confidence_weight"]
        for contribution in metric_contributions.values()
        if contribution["available"]
    )

    return _clip_score(100.0 * available_weight / total_weight)


def _classify_risk_score(score: float | None) -> str:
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


def calculate_company_risk_score(
    metrics: dict[str, float | None],
    sector: str = DEFAULT_COMPANY_SECTOR,
) -> dict[str, Any]:
    """Calculate an interpretable financial risk score from available metrics."""

    # Resolve the requested sector before scoring so the response always
    # reports the effective sector and its baseline category weights.
    resolved_sector = _resolve_sector(sector=sector)
    sector_category_weights = _get_sector_category_weights(
        sector=resolved_sector
    )

    # If no metric payload was provided, return a compact unavailable
    # result instead of expanding every configured metric as missing. This keeps
    # the empty-input case distinct from a partial metric payload.
    if not metrics:
        return {
            # Overall 0-100 risk score. None means no score could be calculated.
            "risk_score": None,
            # Human-readable bucket derived from the overall risk score.
            "risk_bucket": "Unavailable",
            # Data availability confidence. Empty metric input has no coverage.
            "confidence_score": 0.0,
            # Effective sector after applying the default-sector fallback.
            "sector": resolved_sector,
            # Baseline category weights for the effective sector.
            "sector_weights": sector_category_weights,
            # Category weights after removing unavailable categories.
            "adjusted_category_weights": {},
            # Per-category score diagnostics. Empty when no metrics were provided.
            "category_scores": {},
            # Per-metric score diagnostics. Empty when no metrics were provided.
            "metric_contributions": {},
            # Configured metrics that contributed to the final score.
            "metrics_used": [],
            # Configured metrics that were unavailable in the calculation.
            "metrics_missing": [],
            # Explicit explanation for the unavailable score.
            "unavailable_reason": "No metrics were provided.",
        }

    # Score each configured metric independently. Each contribution keeps
    # the observed metric value, scoring thresholds, direction, category, score,
    # availability flag, and weights needed for later aggregation.
    metric_contributions = _build_metric_contributions(metrics=metrics)

    # Aggregate metric-level scores into category-level risk scores. When
    # some metrics in a category are unavailable, the available metrics absorb
    # the missing metric weights within that category.
    category_scores = _calculate_category_scores(
        metric_contributions=metric_contributions
    )

    # Adjust the sector category weights to include only categories with
    # available scores. Missing category weights are redistributed across the
    # available categories before calculating the final company risk score.
    adjusted_category_weights = _adjust_category_weights(
        sector_category_weights=sector_category_weights,
        category_scores=category_scores,
    )

    # Keep only category scores that can contribute to the final weighted
    # average. Categories with no available metric scores stay in the diagnostics
    # but do not enter the final risk score calculation.
    available_category_scores = {
        category_name: category_result["score"]
        for category_name, category_result in category_scores.items()
        if category_result["available"]
    }

    # Combine the available category scores into the overall risk score.
    # The helper returns None when no category can be scored.
    risk_score = weighted_average_or_none(
        values=available_category_scores,
        weights=adjusted_category_weights,
    )

    # Clamp calculated scores to the expected 0-100 range. The score is
    # left as None when no category score was available.
    if risk_score is not None:
        risk_score = _clip_score(risk_score)

    # Build explicit metric availability lists for downstream prompts,
    # UI display, and debugging. These lists are derived from the same
    # contribution records used in the score calculation.
    metrics_used = [
        metric_name
        for metric_name, contribution in metric_contributions.items()
        if contribution["available"]
    ]

    metrics_missing = [
        metric_name
        for metric_name, contribution in metric_contributions.items()
        if not contribution["available"]
    ]

    # Return both the final score and the calculation trace. The trace
    # makes the score auditable: callers can inspect sector weights, adjusted
    # weights, category scores, metric contributions, and missing inputs.
    return {
        # Overall 0-100 risk score, where higher values indicate higher risk.
        "risk_score": risk_score,
        # Human-readable bucket derived from the overall risk score.
        "risk_bucket": _classify_risk_score(score=risk_score),
        # Percentage of configured confidence weight covered by available metrics.
        "confidence_score": _calculate_confidence_score(metric_contributions=metric_contributions),
        # Effective sector after applying the default-sector fallback.
        "sector": resolved_sector,
        # Baseline category weights for the effective sector.
        "sector_weights": sector_category_weights,
        # Category weights after removing unavailable categories and redistributing
        # their weights across available categories.
        "adjusted_category_weights": adjusted_category_weights,
        # Per-category scores, availability flags, missing metrics, and adjusted
        # metric weights used to calculate each category score.
        "category_scores": category_scores,
        # Per-metric values, thresholds, directions, raw scores, availability
        # flags, and configured weights.
        "metric_contributions": metric_contributions,
        # Configured metrics that contributed to the final score.
        "metrics_used": sorted(metrics_used),
        # Configured metrics that were unavailable in the calculation.
        "metrics_missing": sorted(metrics_missing),
    }

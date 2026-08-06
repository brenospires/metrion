"""Macroeconomic risk scoring from normalized macro metrics."""

from typing import Any

from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_risk_metric import (
    MACROECONOMIC_RISK_CONFIGS,
    NEUTRAL_MACROECONOMIC_RISK_SCORE,
    MacroeconomicRiskMetricConfig,
)
from utils.numeric import weighted_average_or_none
from utils.risk_score import (
    classify_risk_score,
    clip_score,
    score_higher_value_is_riskier,
    score_lower_value_is_riskier,
)


def calculate_macroeconomic_metric_risk_score(
    value: float | None,
    config: MacroeconomicRiskMetricConfig,
) -> float | None:
    if config.direction == "higher_is_riskier":
        return score_higher_value_is_riskier(
            value=value,
            low=config.low,
            high=config.high,
        )

    return score_lower_value_is_riskier(
        value=value,
        low=config.low,
        high=config.high,
    )


def calculate_macroeconomic_risk_score(
    metrics: dict[str | MacroeconomicMesures, float | None],
    metric_configs: dict[
        MacroeconomicMesures,
        MacroeconomicRiskMetricConfig,
    ] = MACROECONOMIC_RISK_CONFIGS,
) -> dict[str, Any]:
    metric_contributions = _build_metric_contributions(
        metrics=metrics,
        metric_configs=metric_configs,
    )
    available_scores = {
        measure.value: contribution["risk_score"]
        for measure, contribution in metric_contributions.items()
        if contribution["available"]
    }
    available_weights = {
        measure.value: contribution["metric_weight"]
        for measure, contribution in metric_contributions.items()
        if contribution["available"]
    }
    risk_score = weighted_average_or_none(
        values=available_scores,
        weights=available_weights,
    )

    if risk_score is None:
        risk_score = NEUTRAL_MACROECONOMIC_RISK_SCORE
        unavailable_reason = "No usable macroeconomic metrics were provided."
    else:
        risk_score = clip_score(risk_score)
        unavailable_reason = None

    metrics_used = [
        measure.value
        for measure, contribution in metric_contributions.items()
        if contribution["available"]
    ]
    metrics_missing = [
        measure.value
        for measure, contribution in metric_contributions.items()
        if not contribution["available"]
    ]

    return {
        "macroeconomic_risk_score": risk_score,
        "risk_bucket": classify_risk_score(score=risk_score),
        "metric_contributions": {
            measure.value: contribution
            for measure, contribution in metric_contributions.items()
        },
        "metrics_used": sorted(metrics_used),
        "metrics_missing": sorted(metrics_missing),
        "unavailable_reason": unavailable_reason,
    }


def _build_metric_contributions(
    metrics: dict[str | MacroeconomicMesures, float | None],
    metric_configs: dict[
        MacroeconomicMesures,
        MacroeconomicRiskMetricConfig,
    ],
) -> dict[MacroeconomicMesures, dict[str, Any]]:
    normalized_metrics = _normalize_metric_input(metrics=metrics)
    metric_contributions = {}

    for measure, config in metric_configs.items():
        value = normalized_metrics.get(measure)
        risk_score = calculate_macroeconomic_metric_risk_score(
            value=value,
            config=config,
        )

        metric_contributions[measure] = {
            "metric": measure.value,
            "value": value,
            "risk_score": risk_score,
            "available": risk_score is not None,
            "direction": config.direction,
            "low": config.low,
            "high": config.high,
            "metric_weight": config.weight,
        }

    return metric_contributions


def _normalize_metric_input(
    metrics: dict[str | MacroeconomicMesures, float | None],
) -> dict[MacroeconomicMesures, float | None]:
    normalized_metrics = {}

    for metric_name, value in metrics.items():
        try:
            measure = (
                metric_name
                if isinstance(metric_name, MacroeconomicMesures)
                else MacroeconomicMesures(str(metric_name))
            )
        except ValueError:
            continue

        normalized_metrics[measure] = value

    return normalized_metrics

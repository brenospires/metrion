"""Macroeconomic risk scoring assumptions."""

from dataclasses import dataclass
from typing import Literal

from data_models.macroeconomic_mesures import MacroeconomicMesures


MacroeconomicRiskDirection = Literal[
    "higher_is_riskier",
    "lower_is_riskier",
]


@dataclass(frozen=True)
class MacroeconomicRiskMetricConfig:
    direction: MacroeconomicRiskDirection
    low: float
    high: float
    weight: float


MACROECONOMIC_RISK_CONFIGS: dict[
    MacroeconomicMesures,
    MacroeconomicRiskMetricConfig,
] = {
    MacroeconomicMesures.GDP_GROWTH: MacroeconomicRiskMetricConfig(
        direction="lower_is_riskier",
        low=-2.0,
        high=4.0,
        weight=0.15,
    ),
    MacroeconomicMesures.CPI_INFLATION: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=2.0,
        high=8.0,
        weight=0.15,
    ),
    MacroeconomicMesures.UNEMPLOYMENT_RATE: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=3.5,
        high=8.0,
        weight=0.12,
    ),
    MacroeconomicMesures.POLICY_RATE: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=1.0,
        high=7.0,
        weight=0.10,
    ),
    MacroeconomicMesures.GOV_10Y_YIELD: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=2.0,
        high=6.0,
        weight=0.10,
    ),
    MacroeconomicMesures.YIELD_CURVE_10Y_2Y: MacroeconomicRiskMetricConfig(
        direction="lower_is_riskier",
        low=-1.0,
        high=1.5,
        weight=0.12,
    ),
    MacroeconomicMesures.EXCHANGE_RATE_USD: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=-10.0,
        high=20.0,
        weight=0.08,
    ),
    MacroeconomicMesures.PMI: MacroeconomicRiskMetricConfig(
        direction="lower_is_riskier",
        low=45.0,
        high=55.0,
        weight=0.08,
    ),
    MacroeconomicMesures.INDUSTRIAL_PRODUCTION: MacroeconomicRiskMetricConfig(
        direction="lower_is_riskier",
        low=-5.0,
        high=5.0,
        weight=0.06,
    ),
    MacroeconomicMesures.GOVERNMENT_DEBT_TO_GDP: MacroeconomicRiskMetricConfig(
        direction="higher_is_riskier",
        low=40.0,
        high=120.0,
        weight=0.04,
    ),
}

NEUTRAL_MACROECONOMIC_RISK_SCORE = 50.0

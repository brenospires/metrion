"""Metric-level risk scoring assumptions."""

from dataclasses import dataclass
from typing import Literal


MetricDirection = Literal["higher_is_better", "lower_is_better"]


@dataclass(frozen=True)
class MetricRiskConfig:
    category: str
    direction: MetricDirection
    strong: float
    weak: float
    metric_weight: float
    confidence_weight: float


RISK_METRIC_CONFIGS: dict[str, MetricRiskConfig] = {
    "current_ratio": MetricRiskConfig(
        category="liquidity",
        direction="higher_is_better",
        strong=2.0,
        weak=1.0,
        metric_weight=0.30,
        confidence_weight=0.08,
    ),
    "quick_ratio": MetricRiskConfig(
        category="liquidity",
        direction="higher_is_better",
        strong=1.5,
        weak=0.8,
        metric_weight=0.25,
        confidence_weight=0.07,
    ),
    "cash_ratio": MetricRiskConfig(
        category="liquidity",
        direction="higher_is_better",
        strong=0.50,
        weak=0.10,
        metric_weight=0.20,
        confidence_weight=0.04,
    ),
    "working_capital_to_assets": MetricRiskConfig(
        category="liquidity",
        direction="higher_is_better",
        strong=0.20,
        weak=0.00,
        metric_weight=0.25,
        confidence_weight=0.06,
    ),
    "interest_coverage": MetricRiskConfig(
        category="solvency",
        direction="higher_is_better",
        strong=8.0,
        weak=2.0,
        metric_weight=0.30,
        confidence_weight=0.12,
    ),
    "net_debt_to_ebitda": MetricRiskConfig(
        category="solvency",
        direction="lower_is_better",
        strong=1.0,
        weak=4.0,
        metric_weight=0.30,
        confidence_weight=0.12,
    ),
    "free_cash_flow_to_debt": MetricRiskConfig(
        category="solvency",
        direction="higher_is_better",
        strong=0.30,
        weak=0.00,
        metric_weight=0.25,
        confidence_weight=0.10,
    ),
    "retained_earnings_to_assets": MetricRiskConfig(
        category="solvency",
        direction="higher_is_better",
        strong=0.30,
        weak=0.00,
        metric_weight=0.15,
        confidence_weight=0.05,
    ),
    "debt_to_assets": MetricRiskConfig(
        category="capital_structure",
        direction="lower_is_better",
        strong=0.25,
        weak=0.70,
        metric_weight=0.30,
        confidence_weight=0.10,
    ),
    "debt_to_equity": MetricRiskConfig(
        category="capital_structure",
        direction="lower_is_better",
        strong=0.50,
        weak=2.50,
        metric_weight=0.25,
        confidence_weight=0.08,
    ),
    "liabilities_to_assets": MetricRiskConfig(
        category="capital_structure",
        direction="lower_is_better",
        strong=0.40,
        weak=0.80,
        metric_weight=0.25,
        confidence_weight=0.08,
    ),
    "equity_ratio": MetricRiskConfig(
        category="capital_structure",
        direction="higher_is_better",
        strong=0.50,
        weak=0.20,
        metric_weight=0.20,
        confidence_weight=0.06,
    ),
    "operating_cash_flow_margin": MetricRiskConfig(
        category="cash_flow",
        direction="higher_is_better",
        strong=0.15,
        weak=0.00,
        metric_weight=0.35,
        confidence_weight=0.09,
    ),
    "free_cash_flow_margin": MetricRiskConfig(
        category="cash_flow",
        direction="higher_is_better",
        strong=0.10,
        weak=0.00,
        metric_weight=0.35,
        confidence_weight=0.09,
    ),
    "operating_cash_flow_to_net_income": MetricRiskConfig(
        category="cash_flow",
        direction="higher_is_better",
        strong=1.0,
        weak=0.50,
        metric_weight=0.30,
        confidence_weight=0.04,
    ),
    "gross_margin": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.40,
        weak=0.10,
        metric_weight=0.15,
        confidence_weight=0.03,
    ),
    "operating_margin": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.20,
        weak=0.00,
        metric_weight=0.20,
        confidence_weight=0.05,
    ),
    "ebitda_margin": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.25,
        weak=0.00,
        metric_weight=0.15,
        confidence_weight=0.04,
    ),
    "net_margin": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.15,
        weak=0.00,
        metric_weight=0.20,
        confidence_weight=0.06,
    ),
    "return_on_assets": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.10,
        weak=0.00,
        metric_weight=0.15,
        confidence_weight=0.05,
    ),
    "return_on_equity": MetricRiskConfig(
        category="profitability",
        direction="higher_is_better",
        strong=0.15,
        weak=0.00,
        metric_weight=0.15,
        confidence_weight=0.04,
    ),
}

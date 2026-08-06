import unittest

from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_risk_metric import MacroeconomicRiskMetricConfig
from tools.macroeconomic_risk_score import (
    calculate_macroeconomic_metric_risk_score,
    calculate_macroeconomic_risk_score,
)
from utils.risk_score import classify_risk_score


class TestMacroeconomicRiskScore(unittest.TestCase):
    def test_higher_is_riskier_metric_score(self) -> None:
        config = MacroeconomicRiskMetricConfig(
            direction="higher_is_riskier",
            low=2.0,
            high=8.0,
            weight=1.0,
        )

        score = calculate_macroeconomic_metric_risk_score(
            value=5.0,
            config=config,
        )

        self.assertEqual(score, 50.0)

    def test_lower_is_riskier_metric_score(self) -> None:
        config = MacroeconomicRiskMetricConfig(
            direction="lower_is_riskier",
            low=-2.0,
            high=4.0,
            weight=1.0,
        )

        score = calculate_macroeconomic_metric_risk_score(
            value=1.0,
            config=config,
        )

        self.assertEqual(score, 50.0)

    def test_metric_score_is_clipped(self) -> None:
        high_risk_config = MacroeconomicRiskMetricConfig(
            direction="higher_is_riskier",
            low=2.0,
            high=8.0,
            weight=1.0,
        )
        low_risk_config = MacroeconomicRiskMetricConfig(
            direction="lower_is_riskier",
            low=-2.0,
            high=4.0,
            weight=1.0,
        )

        high_score = calculate_macroeconomic_metric_risk_score(
            value=20.0,
            config=high_risk_config,
        )
        low_score = calculate_macroeconomic_metric_risk_score(
            value=20.0,
            config=low_risk_config,
        )

        self.assertEqual(high_score, 100.0)
        self.assertEqual(low_score, 0.0)

    def test_macro_score_ignores_missing_metrics_and_renormalizes_weights(self) -> None:
        result = calculate_macroeconomic_risk_score(
            metrics={
                MacroeconomicMesures.CPI_INFLATION: 8.0,
                MacroeconomicMesures.UNEMPLOYMENT_RATE: None,
                MacroeconomicMesures.GDP_GROWTH: 4.0,
            },
            metric_configs={
                MacroeconomicMesures.CPI_INFLATION: MacroeconomicRiskMetricConfig(
                    direction="higher_is_riskier",
                    low=2.0,
                    high=8.0,
                    weight=0.75,
                ),
                MacroeconomicMesures.GDP_GROWTH: MacroeconomicRiskMetricConfig(
                    direction="lower_is_riskier",
                    low=-2.0,
                    high=4.0,
                    weight=0.25,
                ),
                MacroeconomicMesures.UNEMPLOYMENT_RATE: MacroeconomicRiskMetricConfig(
                    direction="higher_is_riskier",
                    low=3.5,
                    high=8.0,
                    weight=0.50,
                ),
            },
        )

        self.assertEqual(result["macroeconomic_risk_score"], 75.0)
        self.assertEqual(
            result["metrics_used"],
            ["cpi_inflation", "gdp_growth"],
        )
        self.assertEqual(
            result["metrics_missing"],
            ["unemployment_rate"],
        )

    def test_macro_score_returns_neutral_score_when_no_metrics_are_usable(self) -> None:
        result = calculate_macroeconomic_risk_score(
            metrics={
                "cpi_inflation": None,
                "unknown_metric": 10.0,
            }
        )

        self.assertEqual(result["macroeconomic_risk_score"], 50.0)
        self.assertEqual(result["risk_bucket"], "Moderate risk")
        self.assertEqual(
            result["unavailable_reason"],
            "No usable macroeconomic metrics were provided.",
        )

    def test_classifies_macro_risk_score(self) -> None:
        self.assertEqual(classify_risk_score(None), "Unavailable")
        self.assertEqual(classify_risk_score(10.0), "Very low risk")
        self.assertEqual(classify_risk_score(30.0), "Low")
        self.assertEqual(classify_risk_score(50.0), "Moderate risk")
        self.assertEqual(classify_risk_score(70.0), "High risk")
        self.assertEqual(classify_risk_score(90.0), "Very high risk")


if __name__ == "__main__":
    unittest.main()

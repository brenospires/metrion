import json
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[2]))

from models.financial_statements_probabilities import (
    FinancialStatementsProbabilities,
    build_transition_data,
)


class TestFinancialStatementsProbabilities(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.artifact_path = Path(self.temp_directory.name) / "forecast.json"
        artifact = {
            "schema_version": 1,
            "premise": "Peers represent the market.",
            "scenario_quantiles": {"low": 0.2, "median": 0.5, "high": 0.8},
            "models": {
                "TECHNOLOGY_SOFTWARE|assets": {
                    "sector": "TECHNOLOGY_SOFTWARE",
                    "measure": "assets",
                    "intercept": 0.0,
                    "slope": 1.0,
                    "sigma": 0.1,
                    "degrees_of_freedom": 8.0,
                    "market_low": 3.9318256327,
                    "market_median": 4.6151205168,
                    "market_high": 5.3033049081,
                    "sample_size": 40,
                }
            },
        }
        self.artifact_path.write_text(json.dumps(artifact), encoding="utf-8")
        self.model = FinancialStatementsProbabilities(self.artifact_path)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_forecasts_available_raw_measure_and_probabilities_sum_to_one(self) -> None:
        statement = pd.DataFrame(
            {"end_date": [pd.Timestamp("2024-12-31")], "assets": [100.0]}
        )

        forecasts = self.model.forecast_statement(
            statement,
            "TECHNOLOGY_SOFTWARE",
        )

        forecast = forecasts["assets"]
        probability_sum = sum(
            forecast[name]
            for name in (
                "probability_low",
                "probability_typical",
                "probability_high",
            )
        )
        self.assertAlmostEqual(forecast["projected_median"], 100.0)
        self.assertAlmostEqual(probability_sum, 1.0)
        self.assertEqual(forecast["official_metric"], "SEC US-GAAP Assets")

    def test_builds_separate_one_year_ahead_statement(self) -> None:
        current = pd.DataFrame(
            {"end_date": [pd.Timestamp("2024-12-31")], "assets": [100.0]}
        )
        forecasts = self.model.forecast_statement(
            current,
            "TECHNOLOGY_SOFTWARE",
        )

        proposed = self.model.build_proposed_statement(current, forecasts)

        self.assertEqual(current["end_date"].iloc[0], pd.Timestamp("2024-12-31"))
        self.assertEqual(proposed["end_date"].iloc[0], pd.Timestamp("2025-12-31"))
        self.assertAlmostEqual(proposed["assets"].iloc[0], 100.0)

    def test_builds_signed_log_transitions_without_losing_negative_values(self) -> None:
        statements = pd.DataFrame(
            {
                "ticker": ["TEST", "TEST"],
                "sector": ["TECHNOLOGY_SOFTWARE"] * 2,
                "end_date": pd.to_datetime(["2023-12-31", "2024-12-31"]),
                "net_income": [-10.0, 20.0],
            }
        )

        transitions = build_transition_data(statements)

        self.assertEqual(len(transitions), 1)
        self.assertLess(transitions["current_transformed"].iloc[0], 0.0)
        self.assertGreater(transitions["next_transformed"].iloc[0], 0.0)


if __name__ == "__main__":
    unittest.main()

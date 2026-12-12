import unittest
from datetime import date
from unittest.mock import patch

import pandas as pd

from agents.researcher import ResearcherAgent
from data_models.company_sector import DEFAULT_COMPANY_SECTOR
from tools.macroeconomic_risk_score import calculate_macroeconomic_risk_score
from data_models.time_series_frequency import TimeSeriesFrequency


class FakeSECProvider:
    calls: list[dict[str, object]] = []

    def __init__(self, provider: object) -> None:
        self.provider = provider

    def fetch_financial_statements(
        self,
        ticker: str,
        market: str,
        frequency: TimeSeriesFrequency,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        self.calls.append(
            {
                "ticker": ticker,
                "market": market,
                "frequency": frequency,
                "start_date": start_date,
                "end_date": end_date,
            }
        )
        index = pd.MultiIndex.from_tuples(
            [
                (ticker, pd.Timestamp("2023-12-31")),
                (ticker, pd.Timestamp("2024-12-31")),
            ],
            names=["ticker", "end_date"],
        )
        return pd.DataFrame(
            {
                "assets": [90.0, 100.0],
                "current_assets": [45.0, 55.0],
                "current_liabilities": [30.0, 25.0],
            },
            index=index,
        )


class FakeFredProvider:
    calls: list[dict[str, object]] = []

    def __init__(self, provider: object) -> None:
        self.provider = provider

    def fetch_macroeconomic_metrics(
        self,
        country: str,
        frequency: TimeSeriesFrequency,
        start_date: date,
        end_date: date,
    ) -> pd.DataFrame:
        self.calls.append(
            {
                "country": country,
                "frequency": frequency,
                "start_date": start_date,
                "end_date": end_date,
            }
        )
        index = pd.MultiIndex.from_tuples(
            [
                (2, "USA", "monthly", pd.Timestamp("2024-01-01")),
                (2, "USA", "monthly", pd.Timestamp("2024-02-01")),
            ],
            names=["provider_id", "country", "frequency", "end_date"],
        )
        return pd.DataFrame(
            {
                "cpi_inflation": [8.0, None],
                "gdp_growth": [None, 4.0],
            },
            index=index,
        )


class FakeTrends:
    financial_calls = 0
    macro_calls = 0
    BASELINE_MARKER = 99.0

    def calculate_historical_baseline(
        self,
        df: pd.DataFrame,
        columns: list[str],
        window: int,
    ) -> dict[str, float]:
        if "current_ratio" in columns:
            self.__class__.financial_calls += 1
        else:
            self.__class__.macro_calls += 1

        return {column: self.BASELINE_MARKER for column in columns}


class FakeMetrics:
    METRIC_COLUMNS = ("current_ratio",)

    def calculate_metrics(self, data: pd.DataFrame) -> dict[str, float]:
        current_assets = data["current_assets"].iloc[0]
        current_liabilities = data["current_liabilities"].iloc[0]

        return {"current_ratio": current_assets / current_liabilities}

    def calculate_metric_series(self, data: pd.DataFrame) -> pd.DataFrame:
        rows = [
            {
                "end_date": data["end_date"].iloc[position],
                **self.calculate_metrics(data.iloc[[position]]),
            }
            for position in range(len(data))
        ]
        return pd.DataFrame(rows)


class FakeUnavailableProbabilityModel:
    available = False


class FakeProbabilityModel:
    available = True
    premise = "Peers represent the market."
    scenario_quantiles = {"low": 0.2, "median": 0.5, "high": 0.8}

    def forecast_statement(self, current_statement, sector):
        return {
            "current_assets": {
                "projected_median": 60.0,
                "most_likely_scenario": "typical",
            },
            "current_liabilities": {
                "projected_median": 20.0,
                "most_likely_scenario": "typical",
            },
        }

    def build_proposed_statement(self, current_statement, forecasts):
        proposed = current_statement.copy()
        proposed.loc[:, "current_assets"] = 60.0
        proposed.loc[:, "current_liabilities"] = 20.0
        proposed.loc[:, "end_date"] = pd.Timestamp("2025-12-31")
        return proposed


class TestResearcherAgent(unittest.TestCase):
    def setUp(self) -> None:
        FakeSECProvider.calls = []
        FakeFredProvider.calls = []
        FakeTrends.financial_calls = 0
        FakeTrends.macro_calls = 0

    def _run_researcher(
        self,
        state: dict,
        score_calls: list[tuple[dict, str]] | None = None,
        probability_model=FakeUnavailableProbabilityModel,
    ) -> dict:
        def fake_company_score(metrics: dict, sector: str) -> dict:
            if score_calls is not None:
                score_calls.append((metrics, sector))
            return {"risk_score": 50.0}

        with (
            patch("agents.researcher.SECProvider", FakeSECProvider),
            patch("agents.researcher.FredProvider", FakeFredProvider),
            patch("agents.researcher.TimeSeriesTrends", FakeTrends),
            patch("agents.researcher.CompanyMetrics", FakeMetrics),
            patch(
                "agents.researcher.FinancialStatementsProbabilities",
                probability_model,
            ),
            patch(
                "agents.researcher.calculate_company_risk_score",
                fake_company_score,
            ),
        ):
            return ResearcherAgent(state).retrieve_data()

    def _comparison_state(self, **overrides: object) -> dict:
        state = {
            "status": "ready_for_pipeline",
            "intent": "company_comparison",
            "tickers": ["AAPL", "MSFT"],
            "company_names": ["Apple Inc.", "Microsoft Corp."],
            "economic_sector": ["Technology / Software", "Technology / Software"],
            "start_date": "2023-01-01",
            "end_date": "2024-12-31",
        }
        state.update(overrides)
        return state

    def test_retrieves_data_and_metrics_for_each_comparison_ticker(self) -> None:
        updated = self._run_researcher(self._comparison_state())

        self.assertEqual(set(updated["company_data"]), {"AAPL", "MSFT"})
        self.assertEqual(set(updated["company_metrics"]), {"AAPL", "MSFT"})
        self.assertEqual(len(FakeFredProvider.calls), 1)
        self.assertEqual(FakeTrends.financial_calls, 2)
        self.assertEqual(FakeTrends.macro_calls, 2)
        self.assertEqual(
            [call["ticker"] for call in FakeSECProvider.calls],
            ["AAPL", "MSFT"],
        )
        self.assertNotIn("macro_summary", updated)

    def test_observed_metrics_come_from_latest_raw_period(self) -> None:
        updated = self._run_researcher(self._comparison_state())

        # Latest raw period: current_assets 55 / current_liabilities 25.
        self.assertEqual(updated["company_metrics"]["AAPL"]["current_ratio"], 2.2)
        self.assertEqual(updated["macro_data"]["cpi_inflation"], 8.0)
        self.assertEqual(updated["macro_data"]["gdp_growth"], 4.0)

    def test_risk_scores_use_historical_baselines(self) -> None:
        score_calls: list[tuple[dict, str]] = []

        updated = self._run_researcher(self._comparison_state(), score_calls)

        self.assertEqual(
            [metrics for metrics, _ in score_calls],
            [{"current_ratio": FakeTrends.BASELINE_MARKER}] * 2,
        )
        self.assertEqual(
            updated["company_scoring_metrics"]["AAPL"]["current_ratio"],
            FakeTrends.BASELINE_MARKER,
        )
        self.assertEqual(
            updated["macro_scoring_data"],
            {
                "cpi_inflation": FakeTrends.BASELINE_MARKER,
                "gdp_growth": FakeTrends.BASELINE_MARKER,
            },
        )
        self.assertEqual(
            updated["macro_risk_score"],
            calculate_macroeconomic_risk_score(updated["macro_scoring_data"]),
        )

    def test_missing_economic_sector_falls_back_to_default(self) -> None:
        score_calls: list[tuple[dict, str]] = []

        self._run_researcher(
            self._comparison_state(economic_sector=None),
            score_calls,
        )

        self.assertEqual(
            [sector for _, sector in score_calls],
            [DEFAULT_COMPANY_SECTOR, DEFAULT_COMPANY_SECTOR],
        )

    def test_adds_one_step_ahead_metrics_and_score_when_model_is_available(self) -> None:
        score_calls: list[tuple[dict, str]] = []

        updated = self._run_researcher(
            self._comparison_state(),
            score_calls,
            probability_model=FakeProbabilityModel,
        )

        self.assertEqual(
            updated["company_prospective_metrics"]["AAPL"]["current_ratio"],
            3.0,
        )
        self.assertEqual(
            updated["company_financial_forecasts"]["AAPL"]["premise"],
            "Peers represent the market.",
        )
        self.assertEqual(
            updated["company_prospective_risk_scores"]["AAPL"]["risk_score"],
            50.0,
        )


if __name__ == "__main__":
    unittest.main()

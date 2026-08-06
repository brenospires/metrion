import unittest
from datetime import date
from unittest.mock import patch

import pandas as pd

from agents.researcher import ResearcherAgent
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

    def adjust_financial_statements_by_trend(self, data: pd.DataFrame) -> pd.DataFrame:
        self.__class__.financial_calls += 1
        return data.iloc[[-1]].copy()

    def adjust_macroeconomic_metrics_by_trend(self, data: pd.DataFrame) -> pd.DataFrame:
        self.__class__.macro_calls += 1
        return data.iloc[[-1]].copy()


class FakeMetrics:
    def calculate_metrics(self, data: pd.DataFrame) -> dict[str, float]:
        current_assets = data["current_assets"].iloc[0]
        current_liabilities = data["current_liabilities"].iloc[0]

        return {"current_ratio": current_assets / current_liabilities}


class TestResearcherAgent(unittest.TestCase):
    def setUp(self) -> None:
        FakeSECProvider.calls = []
        FakeFredProvider.calls = []
        FakeTrends.financial_calls = 0
        FakeTrends.macro_calls = 0

    def test_retrieves_data_and_metrics_for_each_comparison_ticker(self) -> None:
        state = {
            "status": "ready_for_pipeline",
            "intent": "company_comparison",
            "tickers": ["AAPL", "MSFT"],
            "company_names": ["Apple Inc.", "Microsoft Corp."],
            "economic_sector": ["Technology / Software", "Technology / Software"],
            "start_date": "2023-01-01",
            "end_date": "2024-12-31",
        }

        with (
            patch("agents.researcher.SECProvider", FakeSECProvider),
            patch("agents.researcher.FredProvider", FakeFredProvider),
            patch("agents.researcher.TimeSeriesTrends", FakeTrends),
            patch("agents.researcher.CompanyMetrics", FakeMetrics),
        ):
            updated = ResearcherAgent(state).retrieve_data()

        self.assertEqual(set(updated["company_data"]), {"AAPL", "MSFT"})
        self.assertEqual(set(updated["company_metrics"]), {"AAPL", "MSFT"})
        self.assertEqual(updated["company_metrics"]["AAPL"]["current_ratio"], 2.2)
        self.assertEqual(updated["company_metrics"]["MSFT"]["current_ratio"], 2.2)
        self.assertEqual(updated["macro_data"]["cpi_inflation"], None)
        self.assertEqual(updated["macro_data"]["gdp_growth"], 4.0)
        self.assertEqual(
            updated["macro_risk_score"]["macroeconomic_risk_score"],
            0.0,
        )
        self.assertEqual(len(FakeFredProvider.calls), 1)
        self.assertEqual(FakeTrends.financial_calls, 2)
        self.assertEqual(FakeTrends.macro_calls, 1)
        self.assertEqual(
            [call["ticker"] for call in FakeSECProvider.calls],
            ["AAPL", "MSFT"],
        )


if __name__ == "__main__":
    unittest.main()

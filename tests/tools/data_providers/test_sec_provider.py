import unittest
from datetime import date

from data_models.data_domain import DataDomain
from data_models.data_provider import DataProvider
from data_models.financial_statement_measure import FinancialStatementMeasure
from data_models.observation_type import ObservationType
from data_models.time_series_frequency import TimeSeriesFrequency
from tools.data_providers.sec import SECProvider


def build_provider() -> DataProvider:
    return DataProvider(
        id=1,
        name="SEC",
        data_domains={DataDomain.COMPANY, DataDomain.FINANCIAL_STATEMENT},
        supported_frequencies={TimeSeriesFrequency.ANNUAL},
    )


class TestSECProvider(unittest.TestCase):
    def test_validates_provider_configuration(self) -> None:
        SECProvider(provider=build_provider(), user_agent="tests@example.com")

        with self.assertRaises(ValueError):
            SECProvider(
                provider=DataProvider(
                    id=1,
                    name="Other",
                    data_domains={DataDomain.COMPANY, DataDomain.FINANCIAL_STATEMENT},
                ),
                user_agent="tests@example.com",
            )

    def test_normalizes_fact_records_and_filters_invalid_items(self) -> None:
        provider = SECProvider(provider=build_provider(), user_agent="tests@example.com")

        valid = provider._normalize_fact_record(
            item={
                "val": "100.5",
                "start": "2024-01-01",
                "end": "2024-12-31",
                "form": "10-K",
                "fy": "2024",
                "filed": "2025-02-01",
            },
            record_name=FinancialStatementMeasure.REVENUE,
            observation_type=ObservationType.PERIOD,
            unit="USD",
            candidate_priority=0,
        )

        self.assertEqual(valid["value"], 100.5)
        self.assertEqual(valid["end_date"], date(2024, 12, 31))
        self.assertEqual(valid["fiscal_year"], 2024)

        invalid = provider._normalize_fact_record(
            item={
                "val": 100.0,
                "end": "2024-12-31",
                "form": "10-K",
            },
            record_name=FinancialStatementMeasure.REVENUE,
            observation_type=ObservationType.PERIOD,
            unit="USD",
            candidate_priority=0,
        )

        self.assertIsNone(invalid)

    def test_selects_canonical_records_by_candidate_priority_and_filing_delay(self) -> None:
        provider = SECProvider(provider=build_provider(), user_agent="tests@example.com")
        records = [
            {
                "record_name": FinancialStatementMeasure.REVENUE,
                "observation_type": ObservationType.PERIOD,
                "end_date": date(2024, 12, 31),
                "unit": "USD",
                "candidate_priority": 1,
                "filed_date": date(2025, 1, 15),
                "value": 90.0,
            },
            {
                "record_name": FinancialStatementMeasure.REVENUE,
                "observation_type": ObservationType.PERIOD,
                "end_date": date(2024, 12, 31),
                "unit": "USD",
                "candidate_priority": 0,
                "filed_date": date(2025, 3, 1),
                "value": 100.0,
            },
        ]

        selected = provider._select_canonical_records(records)

        self.assertEqual(len(selected), 1)
        self.assertEqual(selected[0]["value"], 100.0)

    def test_selects_reporting_unit_from_preferred_measures(self) -> None:
        provider = SECProvider(provider=build_provider(), user_agent="tests@example.com")
        records = [
            {"record_name": FinancialStatementMeasure.REVENUE, "unit": "USD"},
            {"record_name": FinancialStatementMeasure.ASSETS, "unit": "USD"},
            {"record_name": FinancialStatementMeasure.CASH, "unit": "shares"},
        ]

        self.assertEqual(provider._select_reporting_unit(records), "USD")
        self.assertIsNone(provider._select_reporting_unit([]))

    def test_adds_derived_measures_without_overwriting_observed_values(self) -> None:
        provider = SECProvider(provider=build_provider(), user_agent="tests@example.com")
        common = {
            "observation_type": ObservationType.SNAPSHOT,
            "end_date": date(2024, 12, 31),
            "unit": "USD",
            "candidate_priority": 0,
            "filed_date": date(2025, 1, 31),
        }
        records = [
            {**common, "record_name": FinancialStatementMeasure.CURRENT_ASSETS, "value": 100.0},
            {**common, "record_name": FinancialStatementMeasure.CURRENT_LIABILITIES, "value": 40.0},
        ]

        derived = provider._add_derived_measures(records, auxiliary_records=[])

        working_capital = [
            record
            for record in derived
            if record["record_name"] == FinancialStatementMeasure.WORKING_CAPITAL
        ]
        self.assertEqual(working_capital[0]["value"], 60.0)

    def test_fetch_financial_statements_returns_empty_frame_for_no_records(self) -> None:
        provider = SECProvider(provider=build_provider(), user_agent="tests@example.com")
        provider._ticker_cache = {"0": {"ticker": "AAPL", "cik_str": 1, "title": "Apple Inc."}}
        provider._company_facts_cache["AAPL"] = {"facts": {"us-gaap": {}}}

        result = provider.fetch_financial_statements(
            ticker="AAPL",
            market="USA",
            frequency=TimeSeriesFrequency.ANNUAL,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
        )

        self.assertTrue(result.empty)
        self.assertIn("assets", result.columns)


if __name__ == "__main__":
    unittest.main()


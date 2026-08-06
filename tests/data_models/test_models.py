import unittest
from datetime import date

from pydantic import ValidationError

from data_models.company import Company
from data_models.data_domain import DataDomain
from data_models.data_provider import DataProvider
from data_models.financial_statement import FinancialStatement
from data_models.financial_statement_measure import FinancialStatementMeasure
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_metric import MacroeconomicMetric
from data_models.observation_type import ObservationType
from data_models.time_series_frequency import TimeSeriesFrequency


class TestDataModels(unittest.TestCase):
    def test_company_normalizes_ticker(self) -> None:
        company = Company(
            provider_id=1,
            ticker=" $aapl ",
            market="USA",
            name="Apple Inc.",
        )

        self.assertEqual(company.ticker, "AAPL")

    def test_data_provider_requires_at_least_one_domain(self) -> None:
        with self.assertRaises(ValidationError):
            DataProvider(name="Empty", data_domains=set())

    def test_period_financial_statement_requires_start_date(self) -> None:
        with self.assertRaises(ValidationError):
            FinancialStatement(
                provider_id=1,
                ticker="AAPL",
                market="USA",
                measure=FinancialStatementMeasure.REVENUE,
                value=100.0,
                unit="USD",
                observation_type=ObservationType.PERIOD,
                frequency=TimeSeriesFrequency.ANNUAL,
                end_date=date(2024, 12, 31),
                fiscal_year=2024,
                fiscal_period="FY",
            )

    def test_snapshot_financial_statement_rejects_start_date(self) -> None:
        with self.assertRaises(ValidationError):
            FinancialStatement(
                provider_id=1,
                ticker="AAPL",
                market="USA",
                measure=FinancialStatementMeasure.ASSETS,
                value=100.0,
                unit="USD",
                observation_type=ObservationType.SNAPSHOT,
                frequency=TimeSeriesFrequency.ANNUAL,
                start_date=date(2024, 1, 1),
                end_date=date(2024, 12, 31),
                fiscal_year=2024,
                fiscal_period="FY",
            )

    def test_macroeconomic_metric_rejects_start_date_after_end_date(self) -> None:
        with self.assertRaises(ValidationError):
            MacroeconomicMetric(
                provider_id=1,
                country="usa",
                measure=MacroeconomicMesures.CPI_INFLATION,
                value=3.1,
                unit="percent",
                frequency=TimeSeriesFrequency.MONTHLY,
                start_date=date(2024, 2, 1),
                end_date=date(2024, 1, 31),
            )

    def test_macroeconomic_metric_normalizes_country(self) -> None:
        metric = MacroeconomicMetric(
            provider_id=1,
            country=" usa ",
            measure=MacroeconomicMesures.UNEMPLOYMENT_RATE,
            value=4.0,
            unit="percent",
            frequency=TimeSeriesFrequency.MONTHLY,
            end_date=date(2024, 1, 31),
        )

        self.assertEqual(metric.country, "USA")

    def test_valid_provider_accepts_domains_and_frequencies(self) -> None:
        provider = DataProvider(
            name="SEC",
            data_domains={DataDomain.COMPANY, DataDomain.FINANCIAL_STATEMENT},
            supported_frequencies={TimeSeriesFrequency.ANNUAL},
        )

        self.assertIn(DataDomain.COMPANY, provider.data_domains)
        self.assertIn(TimeSeriesFrequency.ANNUAL, provider.supported_frequencies)


if __name__ == "__main__":
    unittest.main()

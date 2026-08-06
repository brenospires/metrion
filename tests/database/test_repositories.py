import tempfile
import unittest
from datetime import date
from pathlib import Path

from data_models.company import Company
from data_models.data_domain import DataDomain
from data_models.data_provider import DataProvider
from data_models.financial_statement import FinancialStatement
from data_models.financial_statement_measure import FinancialStatementMeasure
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_metric import MacroeconomicMetric
from data_models.observation_type import ObservationType
from data_models.time_series_frequency import TimeSeriesFrequency
from database.company_repository import CompanyRepository
from database.data_provider_repository import DataProviderRepository
from database.financial_statement_repository import FinancialStatementRepository
from database.macroeconomic_metric_repository import MacroeconomicMetricRepository


class TestRepositories(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "test.sqlite"
        self.provider_repository = DataProviderRepository(self.db_path)
        self.company_repository = CompanyRepository(self.db_path)
        self.statement_repository = FinancialStatementRepository(self.db_path)
        self.macro_repository = MacroeconomicMetricRepository(self.db_path)
        self.provider_repository.create_table()
        self.company_repository.create_table()
        self.statement_repository.create_table()
        self.macro_repository.create_table()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_provider_upsert_and_lookup_by_domain(self) -> None:
        provider = self.provider_repository.upsert(
            DataProvider(
                name="SEC",
                data_domains={DataDomain.COMPANY, DataDomain.FINANCIAL_STATEMENT},
                supported_frequencies={TimeSeriesFrequency.ANNUAL},
            )
        )

        fetched = self.provider_repository.get_by_name_and_domain(
            "sec",
            DataDomain.FINANCIAL_STATEMENT,
        )

        self.assertEqual(provider.id, fetched.id)
        self.assertIn(DataDomain.FINANCIAL_STATEMENT, fetched.data_domains)

    def test_company_upsert_normalizes_ticker_and_updates_existing_identity(self) -> None:
        provider = self.provider_repository.upsert(
            DataProvider(name="SEC", data_domains={DataDomain.COMPANY})
        )
        first = self.company_repository.upsert(
            Company(
                provider_id=provider.id,
                ticker="aapl",
                market="USA",
                name="Apple Inc.",
            )
        )
        second = self.company_repository.upsert(
            Company(
                provider_id=provider.id,
                ticker="AAPL",
                market="usa",
                name="Apple Incorporated",
            )
        )

        self.assertEqual(first.id, second.id)
        self.assertEqual(second.ticker, "AAPL")
        self.assertEqual(second.name, "Apple Incorporated")

    def test_financial_statement_get_for_period_filters_range_and_measures(self) -> None:
        provider = self.provider_repository.upsert(
            DataProvider(
                name="SEC",
                data_domains={DataDomain.FINANCIAL_STATEMENT},
                supported_frequencies={TimeSeriesFrequency.ANNUAL},
            )
        )
        for measure, value, end_date in [
            (FinancialStatementMeasure.ASSETS, 100.0, date(2023, 12, 31)),
            (FinancialStatementMeasure.REVENUE, 200.0, date(2024, 12, 31)),
        ]:
            self.statement_repository.upsert(
                FinancialStatement(
                    provider_id=provider.id,
                    ticker="AAPL",
                    market="USA",
                    measure=measure,
                    value=value,
                    unit="USD",
                    observation_type=ObservationType.SNAPSHOT,
                    frequency=TimeSeriesFrequency.ANNUAL,
                    end_date=end_date,
                    fiscal_year=end_date.year,
                    fiscal_period="FY",
                )
            )

        statements = self.statement_repository.get_for_period(
            ticker="aapl",
            market="usa",
            frequency=TimeSeriesFrequency.ANNUAL,
            start_date=date(2023, 1, 1),
            end_date=date(2024, 12, 31),
            measures=[FinancialStatementMeasure.REVENUE],
        )

        self.assertEqual(len(statements), 1)
        self.assertEqual(statements[0].measure, FinancialStatementMeasure.REVENUE)
        self.assertEqual(statements[0].value, 200.0)

    def test_macroeconomic_metric_upsert_updates_existing_identity(self) -> None:
        provider = self.provider_repository.upsert(
            DataProvider(
                name="FRED",
                data_domains={DataDomain.MACROECONOMICS},
                supported_frequencies={TimeSeriesFrequency.MONTHLY},
            )
        )
        first = self.macro_repository.upsert(
            MacroeconomicMetric(
                provider_id=provider.id,
                country="usa",
                measure=MacroeconomicMesures.CPI_INFLATION,
                value=3.0,
                unit="percent",
                frequency=TimeSeriesFrequency.MONTHLY,
                end_date=date(2024, 1, 31),
            )
        )
        second = self.macro_repository.upsert(
            MacroeconomicMetric(
                provider_id=provider.id,
                country="USA",
                measure=MacroeconomicMesures.CPI_INFLATION,
                value=3.2,
                unit="percent",
                frequency=TimeSeriesFrequency.MONTHLY,
                end_date=date(2024, 1, 31),
            )
        )

        self.assertEqual(first.id, second.id)
        self.assertEqual(second.country, "USA")
        self.assertEqual(second.value, 3.2)

    def test_macroeconomic_metric_get_for_period_filters_range_and_measures(self) -> None:
        provider = self.provider_repository.upsert(
            DataProvider(
                name="FRED",
                data_domains={DataDomain.MACROECONOMICS},
                supported_frequencies={TimeSeriesFrequency.MONTHLY},
            )
        )
        for measure, value, end_date in [
            (
                MacroeconomicMesures.CPI_INFLATION,
                3.0,
                date(2024, 1, 31),
            ),
            (
                MacroeconomicMesures.UNEMPLOYMENT_RATE,
                4.0,
                date(2024, 2, 29),
            ),
        ]:
            self.macro_repository.upsert(
                MacroeconomicMetric(
                    provider_id=provider.id,
                    country="USA",
                    measure=measure,
                    value=value,
                    unit="percent",
                    frequency=TimeSeriesFrequency.MONTHLY,
                    end_date=end_date,
                )
            )

        metrics = self.macro_repository.get_for_period(
            country="usa",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
            measures=[MacroeconomicMesures.UNEMPLOYMENT_RATE],
        )

        self.assertEqual(len(metrics), 1)
        self.assertEqual(metrics[0].measure, MacroeconomicMesures.UNEMPLOYMENT_RATE)
        self.assertEqual(metrics[0].value, 4.0)


if __name__ == "__main__":
    unittest.main()

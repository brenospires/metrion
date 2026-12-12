import unittest
from datetime import date

import pandas as pd

from data_models.data_domain import DataDomain
from data_models.data_provider import DataProvider
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency
from tools.data_providers.fred import FredProvider


class FakeFredClient:
    def __init__(self, series_by_id: dict[str, pd.Series]) -> None:
        self.calls: list[dict[str, str]] = []
        self.series_by_id = series_by_id

    def get_series(
        self,
        series_id: str,
        observation_start: str,
        observation_end: str,
        **options: str,
    ) -> pd.Series:
        self.calls.append(
            {
                "series_id": series_id,
                "observation_start": observation_start,
                "observation_end": observation_end,
                "options": options,
            }
        )
        return self.series_by_id.get(series_id, pd.Series(dtype="float64"))


def build_provider() -> DataProvider:
    return DataProvider(
        id=2,
        name="FRED",
        data_domains={DataDomain.MACROECONOMICS},
        supported_frequencies=set(TimeSeriesFrequency),
    )


class TestFredProvider(unittest.TestCase):
    def test_validates_provider_configuration(self) -> None:
        FredProvider(
            provider=build_provider(),
            fred_client=FakeFredClient({}),
        )

        with self.assertRaises(ValueError):
            FredProvider(
                provider=DataProvider(
                    id=2,
                    name="Other",
                    data_domains={DataDomain.MACROECONOMICS},
                ),
                fred_client=FakeFredClient({}),
            )

    def test_fetch_macroeconomic_metrics_pivots_supported_measures(self) -> None:
        client = FakeFredClient(
            {
                "CPIAUCSL": pd.Series(
                    [300.0, 301.5],
                    index=pd.to_datetime(["2024-01-01", "2024-02-01"]),
                ),
                "UNRATE": pd.Series(
                    [3.7, 3.9],
                    index=pd.to_datetime(["2024-01-01", "2024-02-01"]),
                ),
            }
        )
        provider = FredProvider(
            provider=build_provider(),
            fred_client=client,
        )

        result = provider.fetch_macroeconomic_metrics(
            country="usa",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 2, 29),
            measures=[
                MacroeconomicMesures.CPI_INFLATION,
                MacroeconomicMesures.UNEMPLOYMENT_RATE,
            ],
        )

        self.assertEqual(
            list(result.columns),
            ["cpi_inflation", "unemployment_rate"],
        )
        self.assertEqual(result.iloc[0]["cpi_inflation"], 300.0)
        self.assertEqual(result.iloc[1]["unemployment_rate"], 3.9)
        self.assertEqual(result.index.names[-1], "end_date")
        self.assertEqual(client.calls[0]["series_id"], "CPIAUCSL")

    def test_fetch_macroeconomic_metrics_returns_empty_frame_for_no_records(self) -> None:
        provider = FredProvider(
            provider=build_provider(),
            fred_client=FakeFredClient({}),
        )

        result = provider.fetch_macroeconomic_metrics(
            country="USA",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 1, 31),
            measures=[MacroeconomicMesures.CPI_INFLATION],
        )

        self.assertTrue(result.empty)
        self.assertIn("cpi_inflation", result.columns)

    def test_fetch_macroeconomic_metrics_rejects_unsupported_measure(self) -> None:
        provider = FredProvider(
            provider=build_provider(),
            fred_client=FakeFredClient({}),
        )

        with self.assertRaises(ValueError):
            provider.fetch_macroeconomic_metrics(
                country="USA",
                frequency=TimeSeriesFrequency.MONTHLY,
                start_date=date(2024, 1, 1),
                measures=[MacroeconomicMesures.PMI],
            )


    def _fetch_single_measure(
        self,
        measure: MacroeconomicMesures,
        series_id: str,
        period_starts: list[str],
        values: list[float],
    ) -> tuple[pd.DataFrame, FakeFredClient]:
        client = FakeFredClient(
            {series_id: pd.Series(values, index=pd.to_datetime(period_starts))}
        )
        provider = FredProvider(provider=build_provider(), fred_client=client)
        result = provider.fetch_macroeconomic_metrics(
            country="USA",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=date(2024, 1, 1),
            end_date=date(2024, 12, 31),
            measures=[measure],
        )
        return result, client

    def test_level_series_are_requested_as_year_over_year_change(self) -> None:
        for measure, series_id in (
            (MacroeconomicMesures.CPI_INFLATION, "CPIAUCSL"),
            (MacroeconomicMesures.INDUSTRIAL_PRODUCTION, "INDPRO"),
        ):
            _, client = self._fetch_single_measure(
                measure, series_id, ["2024-01-01"], [3.1]
            )
            self.assertEqual(client.calls[0]["options"], {"units": "pc1"})

    def test_gdp_uses_real_gdp_change_at_native_quarterly_periods(self) -> None:
        result, client = self._fetch_single_measure(
            MacroeconomicMesures.GDP_GROWTH, "GDPC1", ["2024-04-01"], [2.8]
        )

        self.assertEqual(client.calls[0]["series_id"], "GDPC1")
        self.assertEqual(client.calls[0]["options"], {"units": "pc1"})
        self.assertEqual(
            result.index.get_level_values("end_date")[0],
            pd.Timestamp("2024-06-30"),
        )

    def test_daily_series_are_averaged_into_monthly_periods(self) -> None:
        result, client = self._fetch_single_measure(
            MacroeconomicMesures.GOV_10Y_YIELD, "DGS10", ["2024-02-01"], [4.2]
        )

        self.assertEqual(
            client.calls[0]["options"],
            {"frequency": "m", "aggregation_method": "avg"},
        )
        self.assertEqual(
            result.index.get_level_values("end_date")[0],
            pd.Timestamp("2024-02-29"),
        )

    def test_monthly_series_need_no_conversion(self) -> None:
        _, client = self._fetch_single_measure(
            MacroeconomicMesures.UNEMPLOYMENT_RATE, "UNRATE", ["2024-01-01"], [3.7]
        )

        self.assertEqual(client.calls[0]["options"], {})

if __name__ == "__main__":
    unittest.main()

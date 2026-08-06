import math
from datetime import date
from typing import Any

import pandas as pd
from fredapi import Fred

from config.settings import FRED_API_KEY
from data_models.data_domain import DataDomain
from data_models.data_provider import DataProvider
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency
from tools.data_domains_retrieval.macroeconomics import BaseMacroProvider
from utils.time_series import pivot_time_series


class FredProvider(BaseMacroProvider):
    SERIES_MAP = {
        MacroeconomicMesures.GDP_GROWTH: "GDP",
        MacroeconomicMesures.CPI_INFLATION: "CPIAUCSL",
        MacroeconomicMesures.UNEMPLOYMENT_RATE: "UNRATE",
        MacroeconomicMesures.POLICY_RATE: "FEDFUNDS",
        MacroeconomicMesures.GOV_10Y_YIELD: "DGS10",
        MacroeconomicMesures.YIELD_CURVE_10Y_2Y: "T10Y2Y",
        MacroeconomicMesures.INDUSTRIAL_PRODUCTION: "INDPRO",
    }

    def __init__(
        self,
        provider: DataProvider,
        api_key: str | None = None,
        fred_client: Any | None = None,
    ) -> None:
        self._validate_provider(provider)

        if fred_client is None:
            resolved_api_key = api_key or FRED_API_KEY

            if not resolved_api_key:
                raise ValueError(
                    "FRED_API_KEY is required. "
                    "Set FRED_API_KEY in your .env file or pass api_key explicitly."
                )

            fred_client = Fred(api_key=resolved_api_key)

        self.provider = provider
        self.fred = fred_client

    @property
    def series_map(self) -> dict[MacroeconomicMesures, str]:
        return self.SERIES_MAP

    def fetch_macroeconomic_metrics(
        self,
        country: str,
        frequency: TimeSeriesFrequency,
        start_date: date,
        end_date: date | None = None,
        measures: list[MacroeconomicMesures] | None = None,
    ) -> pd.DataFrame:
        """
        Retrieve canonical FRED macroeconomic metrics without persistence.

        Providing only start_date requests observations with that exact end
        date. Providing both dates requests observations whose end dates fall
        inside the inclusive range.
        """

        configured_frequencies = self.provider.supported_frequencies
        if (
            configured_frequencies is not None
            and frequency not in configured_frequencies
        ):
            raise ValueError(
                f"FRED provider is not configured for {frequency.value} data"
            )

        if end_date is not None and start_date > end_date:
            raise ValueError("start_date cannot be after end_date")

        normalized_country = self._normalize_country(country)
        selected_measures = self._select_measures(measures)
        expected_columns = tuple(measure.value for measure in selected_measures)

        provider_id = self.provider.id
        if provider_id is None:
            raise RuntimeError("FRED macroeconomic provider has no persisted id")

        index_names = (
            "provider_id",
            "country",
            "frequency",
            "end_date",
        )

        if not selected_measures:
            index = pd.MultiIndex.from_tuples([], names=index_names)
            return pd.DataFrame(index=index).convert_dtypes()

        records: list[dict[str, Any]] = []

        for measure in selected_measures:
            series_id = self.series_map[measure]
            records.extend(
                self._fetch_measure_records(
                    series_id=series_id,
                    measure=measure,
                    provider_id=provider_id,
                    country=normalized_country,
                    frequency=frequency,
                    start_date=start_date,
                    end_date=end_date,
                )
            )

        if not records:
            index = pd.MultiIndex.from_tuples([], names=index_names)
            return pd.DataFrame(
                index=index,
                columns=expected_columns,
            ).convert_dtypes()

        return pivot_time_series(
            records,
            values="value",
            columns="measure",
            timestamp="end_date",
            group_columns=index_names[:-1],
            expected_columns=expected_columns,
        )

    def _fetch_measure_records(
        self,
        series_id: str,
        measure: MacroeconomicMesures,
        provider_id: int,
        country: str,
        frequency: TimeSeriesFrequency,
        start_date: date,
        end_date: date | None,
    ) -> list[dict[str, Any]]:
        series = self.fred.get_series(
            series_id,
            observation_start=start_date.isoformat(),
            observation_end=(
                end_date.isoformat()
                if end_date is not None
                else start_date.isoformat()
            ),
        )
        records: list[dict[str, Any]] = []

        for date_value, raw_value in series.items():
            value = self._safe_float(raw_value)
            observation_date = self._parse_date(date_value)

            if value is None or observation_date is None:
                continue

            if end_date is None and observation_date != start_date:
                continue

            records.append(
                {
                    "provider_id": provider_id,
                    "country": country,
                    "frequency": frequency.value,
                    "end_date": observation_date,
                    "measure": measure.value,
                    "value": value,
                }
            )

        return records

    def _select_measures(
        self,
        measures: list[MacroeconomicMesures] | None,
    ) -> list[MacroeconomicMesures]:
        if measures is None:
            return list(self.series_map)

        unsupported_measures = [
            measure
            for measure in measures
            if measure not in self.series_map
        ]

        if unsupported_measures:
            unsupported_values = ", ".join(
                sorted(measure.value for measure in unsupported_measures)
            )
            raise ValueError(f"FRED does not support measures: {unsupported_values}")

        return measures

    @staticmethod
    def _normalize_country(country: str) -> str:
        normalized_country = country.strip().casefold()
        country_aliases = {
            "us",
            "usa",
            "united states",
            "united states of america",
        }

        if normalized_country not in country_aliases:
            raise ValueError("FRED macroeconomic metrics currently support USA only")

        return "USA"

    @staticmethod
    def _parse_date(value: Any) -> date | None:
        if value is None:
            return None

        if isinstance(value, date):
            return value

        if hasattr(value, "date"):
            return value.date()

        try:
            return date.fromisoformat(str(value)[:10])
        except ValueError:
            return None

    @staticmethod
    def _safe_float(value: Any) -> float | None:
        if value is None or isinstance(value, bool):
            return None

        try:
            numeric_value = float(value)
        except (TypeError, ValueError):
            return None

        return numeric_value if math.isfinite(numeric_value) else None

    @staticmethod
    def _validate_provider(provider: DataProvider) -> None:
        if provider.id is None:
            raise ValueError("FRED provider must have a persisted id")

        if provider.name.casefold() != "fred":
            raise ValueError(
                f"Expected FRED provider, received {provider.name!r}"
            )

        if DataDomain.MACROECONOMICS not in provider.data_domains:
            raise ValueError("FRED provider does not support macroeconomics data")

        if not provider.active:
            raise ValueError("FRED provider must be active")

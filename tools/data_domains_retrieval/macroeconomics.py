from abc import ABC, abstractmethod
from datetime import date
from typing import ClassVar

import pandas as pd

from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency


class BaseMacroProvider(ABC):
    SERIES_MAP: ClassVar[dict[MacroeconomicMesures, str]]

    @property
    @abstractmethod
    def series_map(self) -> dict[MacroeconomicMesures, str]:
        """Map generic macro metrics to provider-specific series IDs."""
        raise NotImplementedError

    @abstractmethod
    def fetch_macroeconomic_metrics(
        self,
        country: str,
        frequency: TimeSeriesFrequency,
        start_date: date,
        end_date: date | None = None,
        measures: list[MacroeconomicMesures] | None = None,
    ) -> pd.DataFrame:
        """Retrieve and normalize macroeconomic metrics without persistence."""

        ...

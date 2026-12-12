"""Historical baselines that soften one-off anomalies before risk scoring."""

from statistics import median

import pandas as pd

from utils.numeric import to_float_or_none


class TimeSeriesTrends:
    def calculate_historical_baseline(
        self,
        df: pd.DataFrame,
        columns: list[str] | tuple[str, ...],
        window: int,
    ) -> dict[str, float | None]:
        """
        Estimate each column's value at t-1 from the periods before the latest one.

        The latest period is excluded, and the baseline is a Theil-Sen line fitted
        to the last ``window`` historical periods, read at t-1. Columns whose
        latest observed value is missing return ``None``. Series with fewer than
        ``window + 1`` periods return the latest observed values unchanged.
        """

        if df.empty:
            raise ValueError("Time-series DataFrame is empty")
        if "end_date" not in df.columns:
            raise ValueError("Time-series data requires an end_date column")

        df = df.sort_values(by=["end_date"])
        latest_row = df.iloc[-1]
        history = df.iloc[:-1].tail(window)
        has_enough_history = len(df) > window

        if not has_enough_history:
            print(
                f"[TRENDS] {len(df)} periods available; a baseline needs "
                f"{window + 1}. Using latest observed values for scoring."
            )

        baselines: dict[str, float | None] = {}

        for column in columns:
            if column not in df.columns:
                baselines[column] = None
                continue

            latest_value = to_float_or_none(latest_row[column])
            if latest_value is None or not has_enough_history:
                baselines[column] = latest_value
                continue

            baselines[column] = self._theil_sen_value_at_last_position(
                history[column].tolist()
            )

        return baselines

    @staticmethod
    def _theil_sen_value_at_last_position(values: list[object]) -> float | None:
        """Fit a Theil-Sen line by position and return its value at the last one."""

        points = [
            (position, value)
            for position, raw_value in enumerate(values)
            if (value := to_float_or_none(raw_value)) is not None
        ]
        if len(points) < 2:
            return None

        slope = median(
            (right_value - left_value) / (right_position - left_position)
            for index, (left_position, left_value) in enumerate(points)
            for right_position, right_value in points[index + 1:]
        )
        intercept = median(value - slope * position for position, value in points)

        return intercept + slope * (len(values) - 1)

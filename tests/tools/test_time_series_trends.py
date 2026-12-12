import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.append(str(Path(__file__).resolve().parents[2]))

from tools.time_series_trends import TimeSeriesTrends


def _yearly_frame(**columns: list[float | None]) -> pd.DataFrame:
    periods = len(next(iter(columns.values())))
    end_dates = pd.date_range("2018-12-31", periods=periods, freq="YE")
    return pd.DataFrame({"end_date": end_dates, **columns})


class TestCalculateHistoricalBaseline(unittest.TestCase):
    def setUp(self) -> None:
        self.trends = TimeSeriesTrends()

    def test_steady_trend_returns_the_t_minus_1_value(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 2.0, 3.0, 4.0, 5.0, 6.0])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertAlmostEqual(baseline["net_margin"], 5.0)

    def test_spike_in_latest_period_does_not_affect_baseline(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 2.0, 3.0, 4.0, 5.0, 100.0])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertAlmostEqual(baseline["net_margin"], 5.0)

    def test_single_historical_spike_is_muted(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 1.1, 1.2, 5.0, 1.4, 1.5])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertAlmostEqual(baseline["net_margin"], 1.4)

    def test_sorts_by_end_date_before_excluding_latest_period(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 2.0, 3.0, 4.0, 5.0, 100.0])
        shuffled = data.iloc[[5, 0, 3, 1, 4, 2]]

        baseline = self.trends.calculate_historical_baseline(
            shuffled, ["net_margin"], window=5
        )

        self.assertAlmostEqual(baseline["net_margin"], 5.0)

    def test_missing_latest_value_returns_none(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 2.0, 3.0, 4.0, 5.0, None])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertIsNone(baseline["net_margin"])

    def test_fewer_than_two_historical_points_returns_none(self) -> None:
        data = _yearly_frame(net_margin=[None, None, None, None, 5.0, 6.0])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertIsNone(baseline["net_margin"])

    def test_short_series_returns_latest_observed_values(self) -> None:
        data = _yearly_frame(net_margin=[1.0, 2.0, 9.0])

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin"], window=5
        )

        self.assertEqual(baseline["net_margin"], 9.0)

    def test_ignores_unrequested_columns_and_returns_none_for_absent_ones(self) -> None:
        data = _yearly_frame(
            net_margin=[1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
            unknown=[1.0, 1.0, 1.0, 1.0, 1.0, 1.0],
        )

        baseline = self.trends.calculate_historical_baseline(
            data, ["net_margin", "current_ratio"], window=5
        )

        self.assertEqual(set(baseline), {"net_margin", "current_ratio"})
        self.assertIsNone(baseline["current_ratio"])

    def test_requires_end_date_column(self) -> None:
        with self.assertRaises(ValueError):
            self.trends.calculate_historical_baseline(
                pd.DataFrame({"net_margin": [3.0]}), ["net_margin"], window=5
            )

    def test_rejects_empty_dataframe(self) -> None:
        with self.assertRaises(ValueError):
            self.trends.calculate_historical_baseline(
                pd.DataFrame(), ["net_margin"], window=5
            )


if __name__ == "__main__":
    unittest.main()

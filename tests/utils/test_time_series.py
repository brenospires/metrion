import unittest

import pandas as pd

from datetime import date

from utils.time_series import (
    period_end_date,
    pivot_time_series,
    drop_incomplete_periods,
)


class TestTimeSeriesUtilities(unittest.TestCase):
    def test_pivot_time_series_orders_expected_columns_and_rejects_duplicates(self) -> None:
        records = [
            {
                "ticker": "AAPL",
                "end_date": "2024-12-31",
                "measure": "revenue",
                "value": 100.0,
            },
            {
                "ticker": "AAPL",
                "end_date": "2024-12-31",
                "measure": "assets",
                "value": 200.0,
            },
        ]

        result = pivot_time_series(
            records,
            values="value",
            columns="measure",
            timestamp="end_date",
            group_columns=("ticker",),
            expected_columns=("assets", "revenue", "cash"),
        )

        self.assertEqual(list(result.columns), ["assets", "revenue", "cash"])
        self.assertEqual(result.loc[("AAPL", pd.Timestamp("2024-12-31")), "assets"], 200)
        self.assertTrue(pd.isna(result["cash"].iloc[0]))

        with self.assertRaises(ValueError):
            pivot_time_series(
                records + [records[0]],
                values="value",
                columns="measure",
                timestamp="end_date",
                group_columns=("ticker",),
            )


    def test_period_end_date_moves_period_start_to_period_end(self) -> None:
        self.assertEqual(period_end_date(date(2024, 2, 1), "monthly"), date(2024, 2, 29))
        self.assertEqual(period_end_date(date(2024, 4, 1), "quarterly"), date(2024, 6, 30))
        self.assertEqual(period_end_date(date(2024, 1, 1), "annual"), date(2024, 12, 31))
        self.assertEqual(period_end_date(date(2024, 5, 7), "daily"), date(2024, 5, 7))

    def test_period_end_date_rejects_unknown_frequency(self) -> None:
        with self.assertRaises(ValueError):
            period_end_date(date(2024, 1, 1), "weekly")

    def test_drop_incomplete_periods_keeps_only_finished_periods(self) -> None:
        data = pd.DataFrame(
            {
                "end_date": pd.to_datetime(["2026-10-31", "2026-11-30", "2026-12-31"]),
                "gov_10y_yield": [4.1, 4.2, 4.3],
            }
        )

        complete = drop_incomplete_periods(data, date(2026, 12, 10))

        self.assertEqual(list(complete["gov_10y_yield"]), [4.1, 4.2])

    def test_drop_incomplete_periods_requires_end_date(self) -> None:
        with self.assertRaises(ValueError):
            drop_incomplete_periods(pd.DataFrame({"x": [1]}), date(2026, 1, 1))

if __name__ == "__main__":
    unittest.main()

import unittest

import pandas as pd

from utils.time_series import (
    pivot_time_series,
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


if __name__ == "__main__":
    unittest.main()

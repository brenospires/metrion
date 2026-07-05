import unittest

import pandas as pd

from tests.fakes import FakeLLMResponse
from utils.dataframe import get_single_row_value, with_end_date_column
from utils.json import parse_planner_json
from utils.numeric import (
    divide_or_none,
    is_finite_number,
    subtract_or_none,
    to_float_or_none,
)
from utils.tokens import update_token_usage


class TestUtilityFunctions(unittest.TestCase):
    def test_numeric_helpers_preserve_missing_data(self) -> None:
        self.assertEqual(to_float_or_none("2.5"), 2.5)
        self.assertIsNone(to_float_or_none("not numeric"))
        self.assertIsNone(divide_or_none(10, 0))
        self.assertEqual(subtract_or_none(10, 3), 7.0)

    def test_numeric_helpers_reject_booleans_and_non_finite_values(self) -> None:
        self.assertFalse(is_finite_number(True))
        self.assertFalse(is_finite_number(float("inf")))
        self.assertFalse(is_finite_number(float("nan")))
        self.assertTrue(is_finite_number(2.5))

        self.assertIsNone(to_float_or_none(True))
        self.assertIsNone(to_float_or_none(float("inf")))
        self.assertIsNone(to_float_or_none(float("nan")))

    def test_dataframe_helpers_read_single_row_and_reset_end_date_index(self) -> None:
        index = pd.MultiIndex.from_tuples(
            [("AAPL", pd.Timestamp("2024-12-31"))],
            names=["ticker", "end_date"],
        )
        data = pd.DataFrame({"assets": [100.0]}, index=index)

        with_end_date = with_end_date_column(data)

        self.assertEqual(get_single_row_value(with_end_date, "assets"), 100.0)
        self.assertIn("end_date", with_end_date.columns)
        self.assertIsNone(get_single_row_value(with_end_date, "missing"))

    def test_parse_planner_json_accepts_fenced_json_and_plain_chat(self) -> None:
        parsed = parse_planner_json('```json\n{"intent": "chat", "status": "done"}\n```')

        self.assertEqual(parsed["intent"], "chat")
        self.assertEqual(parse_planner_json("hello")["answer"], "hello")

    def test_update_token_usage_updates_totals_and_agent_counters(self) -> None:
        state = {
            "prompt_tokens": 1,
            "output_tokens": 2,
            "total_tokens": 3,
            "context_window_tokens": 100,
            "llm_usage_by_agent": {},
        }

        update_token_usage(state, FakeLLMResponse("ok", 4, 6), "messenger")

        self.assertEqual(state["prompt_tokens"], 5)
        self.assertEqual(state["output_tokens"], 8)
        self.assertEqual(state["total_tokens"], 13)
        self.assertEqual(state["messenger_total_tokens"], 10)
        self.assertEqual(state["context_memory_pct"], 13.0)


if __name__ == "__main__":
    unittest.main()

import unittest

from agents.messenger import MessengerAgent
from tests.fakes import FakeLLM


class TestMessengerAgent(unittest.TestCase):
    def test_company_comparison_renders_prompt_and_updates_answer(self) -> None:
        llm = FakeLLM("# Apple Inc. (AAPL) vs Microsoft Corp. (MSFT)")
        state = {
            "status": "ready_for_response",
            "intent": "company_comparison",
            "user_query": "Compare liquidity",
            "tickers": ["AAPL", "MSFT"],
            "company_names": ["Apple Inc.", "Microsoft Corp."],
            "start_date": "2021-01-01",
            "end_date": "2024-12-31",
            "company_data": {
                "AAPL": {"assets": {0: 100.0}, "cash": {0: None}},
                "MSFT": {"assets": {0: 200.0}, "cash": {0: 50.0}},
            },
            "company_metrics": {
                "AAPL": {"current_ratio": 1.2, "cash_ratio": None},
                "MSFT": {"current_ratio": 1.8, "cash_ratio": 0.5},
            },
            "macro_data": {
                "cpi_inflation": 3.5,
                "gdp_growth": None,
            },
            "macro_risk_score": {
                "macroeconomic_risk_score": 42.0,
                "risk_bucket": "Moderate risk",
            },
            "llm_usage_by_agent": {},
            "context_window_tokens": 1000,
        }

        updated = MessengerAgent(state, llm=llm).generate_response()

        self.assertEqual(updated["status"], "done")
        self.assertEqual(
            updated["answer"],
            "# Apple Inc. (AAPL) vs Microsoft Corp. (MSFT)",
        )
        self.assertEqual(updated["last_report"], updated["answer"])
        self.assertEqual(updated["last_metrics"], updated["company_metrics"])
        rendered_prompt = llm.prompts[0]
        self.assertIn("Apple Inc. (AAPL) vs Microsoft Corp. (MSFT)", rendered_prompt)
        self.assertIn("Company 1 Adjusted Metrics", rendered_prompt)
        self.assertIn("Company 2 Adjusted Metrics", rendered_prompt)
        self.assertIn("Trend-Adjusted Macroeconomic Data", rendered_prompt)
        self.assertIn("Macroeconomic Risk Score", rendered_prompt)
        self.assertNotIn("cash_ratio': None", rendered_prompt)
        self.assertNotIn("gdp_growth': None", rendered_prompt)

    def test_follow_up_without_prior_report_uses_no_analysis_response(self) -> None:
        state = {
            "status": "ready_for_response",
            "intent": "follow_up",
            "user_query": "Explain that",
            "llm_usage_by_agent": {},
            "context_window_tokens": 1000,
        }

        updated = MessengerAgent(state, llm=FakeLLM("unused")).generate_response()

        self.assertEqual(updated["status"], "ready_for_response")
        self.assertIn("company", updated["answer"].lower())


    def _follow_up_state(self, history: list[dict[str, str]]) -> dict:
        return {
            "status": "ready_for_response",
            "intent": "follow_up",
            "user_query": "And compared to last year?",
            "last_report": "Prior report",
            "last_metrics": {"AAPL": {"current_ratio": 1.2}},
            "follow_up_history": history,
            "llm_usage_by_agent": {},
            "context_window_tokens": 1000,
        }

    def test_follow_up_prompt_includes_previous_turns_in_order(self) -> None:
        llm = FakeLLM("Follow-up answer")
        history = [
            {"question": "Why is leverage high?", "answer": "Debt grew."},
            {"question": "Is that a problem?", "answer": "Moderately."},
        ]

        MessengerAgent(self._follow_up_state(history), llm=llm).generate_response()

        prompt = llm.prompts[0]
        self.assertIn("Q1: Why is leverage high?\nA1: Debt grew.", prompt)
        self.assertIn("Q2: Is that a problem?\nA2: Moderately.", prompt)
        self.assertLess(prompt.index("Q1:"), prompt.index("Q2:"))

    def test_follow_up_prompt_marks_empty_history(self) -> None:
        llm = FakeLLM("Follow-up answer")

        MessengerAgent(self._follow_up_state([]), llm=llm).generate_response()

        self.assertIn("No previous follow-up questions.", llm.prompts[0])

if __name__ == "__main__":
    unittest.main()

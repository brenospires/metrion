import unittest
from unittest.mock import patch

from workflow.routes import get_route


class FakePlannerAgent:
    def get_status(self, query: str, current_state: dict | None = None) -> dict:
        return {
            "status": "ready_for_pipeline",
            "intent": "company_comparison",
            "user_query": query,
            "tickers": ["AAPL", "MSFT"],
            "company_names": ["Apple Inc.", "Microsoft Corp."],
            "start_date": "2021-01-01",
            "end_date": "2024-12-31",
            "missing_inputs": [],
            "follow_up_questions": [],
            "answer": "",
            "llm_usage_by_agent": {},
            "context_window_tokens": 1000,
        }


class FakeResearcherAgent:
    def __init__(self, state: dict) -> None:
        self.state = state

    def retrieve_data(self) -> dict:
        self.state["company_data"] = {
            "AAPL": {"assets": {0: 100.0}, "cash": {0: 20.0}},
            "MSFT": {"assets": {0: 200.0}, "cash": {0: 80.0}},
        }
        self.state["company_metrics"] = {
            "AAPL": {"current_ratio": 1.2, "cash_ratio": 0.4},
            "MSFT": {"current_ratio": 1.8, "cash_ratio": 0.8},
        }
        return self.state


class FakeMessengerAgent:
    def __init__(self, state: dict) -> None:
        self.state = state

    def generate_response(self) -> dict:
        aapl_ratio = self.state["company_metrics"]["AAPL"]["current_ratio"]
        msft_ratio = self.state["company_metrics"]["MSFT"]["current_ratio"]
        self.state["answer"] = f"Compared AAPL ({aapl_ratio}) with MSFT ({msft_ratio})."
        self.state["status"] = "done"
        self.state["last_report"] = self.state["answer"]
        self.state["last_metrics"] = self.state["company_metrics"]
        return self.state


class TestCompanyComparisonFlow(unittest.TestCase):
    def test_company_comparison_flow_returns_report_and_follow_up_ready_state(self) -> None:
        state = {
            "status": "ready_for_response",
            "intent": "chat",
            "tickers": [],
            "company_names": [],
            "start_date": None,
            "end_date": None,
        }

        with (
            patch("workflow.routes.PlannerAgent", FakePlannerAgent),
            patch("workflow.routes.ResearcherAgent", FakeResearcherAgent),
            patch("workflow.routes.MessengerAgent", FakeMessengerAgent),
        ):
            updated = get_route(state, "Compare Apple and Microsoft liquidity")

        self.assertEqual(updated["answer"], "Compared AAPL (1.2) with MSFT (1.8).")
        self.assertEqual(updated["status"], "ready_for_response")
        self.assertEqual(updated["intent"], "follow_up")
        self.assertEqual(set(updated["last_metrics"]), {"AAPL", "MSFT"})


if __name__ == "__main__":
    unittest.main()


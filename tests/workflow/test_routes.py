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
        }


class FakeResearcherAgent:
    def __init__(self, state: dict) -> None:
        self.state = state

    def retrieve_data(self) -> dict:
        self.state["company_data"] = {
            "AAPL": {"assets": {0: 100.0}},
            "MSFT": {"assets": {0: 200.0}},
        }
        self.state["company_metrics"] = {
            "AAPL": {"current_ratio": 1.2},
            "MSFT": {"current_ratio": 1.8},
        }
        return self.state


class FakeMessengerAgent:
    def __init__(self, state: dict) -> None:
        self.state = state

    def generate_response(self) -> dict:
        self.state["answer"] = "Comparison report"
        self.state["status"] = "done"
        self.state["last_report"] = "Comparison report"
        self.state["last_metrics"] = self.state["company_metrics"]
        return self.state


class TestRoutes(unittest.TestCase):
    def test_company_comparison_runs_researcher_and_messenger(self) -> None:
        initial_state = {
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
            updated = get_route(initial_state, "Compare Apple and Microsoft")

        self.assertEqual(updated["answer"], "Comparison report")
        self.assertEqual(updated["status"], "ready_for_response")
        self.assertEqual(updated["intent"], "follow_up")
        self.assertEqual(updated["last_metrics"]["AAPL"]["current_ratio"], 1.2)
        self.assertIn("planner", updated["agents_passed"])
        self.assertIn("researcher", updated["agents_passed"])
        self.assertIn("messenger", updated["agents_passed"])

    def test_collecting_inputs_returns_without_researcher_or_messenger(self) -> None:
        class CollectingPlannerAgent:
            def get_status(self, query: str, current_state: dict | None = None) -> dict:
                return {
                    "status": "collecting_inputs",
                    "intent": "company_comparison",
                    "tickers": ["AAPL"],
                    "company_names": ["Apple Inc."],
                    "missing_inputs": ["second_company"],
                    "follow_up_questions": ["Which peer?"],
                    "answer": "",
                }

        with patch("workflow.routes.PlannerAgent", CollectingPlannerAgent):
            updated = get_route({}, "Compare Apple")

        self.assertEqual(updated["status"], "collecting_inputs")
        self.assertEqual(updated["follow_up_questions"], ["Which peer?"])
        self.assertEqual(updated["agents_passed"], ["planner"])

    def test_unsupported_intent_returns_directly(self) -> None:
        class UnsupportedPlannerAgent:
            def get_status(self, query: str, current_state: dict | None = None) -> dict:
                return {
                    "status": "unsupported",
                    "intent": "unsupported",
                    "answer": "Unsupported request",
                }

        with patch("workflow.routes.PlannerAgent", UnsupportedPlannerAgent):
            updated = get_route({}, "Trade this stock for me")

        self.assertEqual(updated["status"], "unsupported")
        self.assertEqual(updated["tickers"], [])
        self.assertEqual(updated["company_names"], [])

    def test_follow_up_preserves_previous_report_for_messenger(self) -> None:
        class FollowUpPlannerAgent:
            def get_status(self, query: str, current_state: dict | None = None) -> dict:
                return {
                    "status": "ready_for_response",
                    "intent": "follow_up",
                    "answer": "",
                    "llm_usage_by_agent": {},
                }

        class CapturingMessengerAgent:
            seen_last_report = None

            def __init__(self, state: dict) -> None:
                self.state = state

            def generate_response(self) -> dict:
                CapturingMessengerAgent.seen_last_report = self.state["last_report"]
                self.state["answer"] = "Follow-up answer"
                self.state["status"] = "ready_for_response"
                return self.state

        state = {
            "last_report": "Prior report",
            "last_metrics": {"AAPL": {"current_ratio": 1.2}},
        }

        with (
            patch("workflow.routes.PlannerAgent", FollowUpPlannerAgent),
            patch("workflow.routes.MessengerAgent", CapturingMessengerAgent),
        ):
            updated = get_route(state, "Explain that")

        self.assertEqual(updated["answer"], "Follow-up answer")
        self.assertEqual(CapturingMessengerAgent.seen_last_report, "Prior report")


if __name__ == "__main__":
    unittest.main()

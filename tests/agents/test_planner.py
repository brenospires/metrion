import unittest

from agents.planner import PlannerAgent
from tests.fakes import FakeLLM


class TestPlannerAgent(unittest.TestCase):
    def test_company_comparison_with_two_companies_is_ready_for_pipeline(self) -> None:
        planner = PlannerAgent(
            llm=FakeLLM(
                {
                    "intent": "company_comparison",
                    "tickers": ["aapl", "msft"],
                    "company_names": ["apple", "microsoft"],
                    "start_date": "2021-01-01",
                    "end_date": "2024-12-31",
                    "missing_inputs": [],
                    "follow_up_questions": [],
                }
            )
        )

        state = planner.get_state("Compare Apple and Microsoft")

        self.assertEqual(state["intent"], "company_comparison")
        self.assertEqual(state["status"], "ready_for_pipeline")
        self.assertEqual(state["tickers"], ["AAPL", "MSFT"])
        self.assertEqual(state["company_names"], ["Apple", "Microsoft"])

    def test_company_comparison_missing_peer_collects_second_company(self) -> None:
        planner = PlannerAgent(
            llm=FakeLLM(
                {
                    "intent": "company_comparison",
                    "tickers": ["AAPL"],
                    "company_names": ["Apple"],
                    "start_date": "2021-01-01",
                    "end_date": "2024-12-31",
                    "missing_inputs": [],
                    "follow_up_questions": [],
                }
            )
        )

        state = planner.get_state("Compare Apple")

        self.assertEqual(state["status"], "collecting_inputs")
        self.assertEqual(state["missing_inputs"], ["second_company"])
        self.assertEqual(len(state["follow_up_questions"]), 1)


if __name__ == "__main__":
    unittest.main()


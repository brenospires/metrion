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


    def test_follow_up_keeps_analysis_context_the_llm_does_not_echo(self) -> None:
        history = [{"question": "Why?", "answer": "Because."}]
        current_state = {
            "status": "done",
            "intent": "chat",
            "last_report": "Prior report",
            "last_metrics": {"AAPL": {"current_ratio": 1.2}},
            "last_score": {"AAPL": {"risk_score": 40.0}},
            "current_company": ["Apple"],
            "follow_up_history": history,
        }
        llm = FakeLLM(
            {
                "intent": "follow_up",
                "tickers": [],
                "company_names": [],
                "economic_sector": [],
                "start_date": None,
                "end_date": None,
                "answer": "",
            }
        )

        state = PlannerAgent(llm=llm).get_state(
            "And compared to last year?", current_state=current_state
        )

        self.assertEqual(state["status"], "ready_for_response")
        self.assertEqual(state["last_report"], "Prior report")
        self.assertEqual(state["last_metrics"], {"AAPL": {"current_ratio": 1.2}})
        self.assertEqual(state["last_score"], {"AAPL": {"risk_score": 40.0}})
        self.assertEqual(state["current_company"], ["Apple"])
        self.assertEqual(state["follow_up_history"], history)
        self.assertNotIn("Because.", llm.prompts[0])

if __name__ == "__main__":
    unittest.main()


import unittest
from types import SimpleNamespace
import unittest.mock

import ui.app as app
from ui.app import build_initial_state, build_response_message, compact_debug_state


class TestAppHelpers(unittest.TestCase):
    def test_build_initial_state_sets_chat_defaults_and_token_limits(self) -> None:
        state = build_initial_state(model_context_tokens=2048)

        self.assertEqual(state["status"], "ready_for_response")
        self.assertEqual(state["intent"], "chat")
        self.assertEqual(state["context_window_tokens"], 2048)
        self.assertEqual(state["planner_token_limit"], 2048)
        self.assertEqual(state["messenger_token_limit"], 2048)

    def test_build_response_message_prefers_existing_answer(self) -> None:
        state = {"status": "ready_for_pipeline", "answer": "Final report"}

        self.assertEqual(build_response_message(state), "Final report")

    def test_build_response_message_formats_collecting_inputs(self) -> None:
        state = {
            "status": "collecting_inputs",
            "answer": "",
            "follow_up_questions": ["Which company?"],
        }

        response = build_response_message(state)

        self.assertIn("I need more information", response)
        self.assertIn("- Which company?", response)
        self.assertEqual(state["answer"], response)

    def test_build_response_message_handles_status_fallbacks(self) -> None:
        self.assertEqual(
            build_response_message({"status": "ready_for_pipeline", "answer": ""}),
            "Gathering data for your request...",
        )
        self.assertIn(
            "ready for analysis",
            build_response_message({"status": "ready_for_response", "answer": ""}),
        )
        self.assertIn(
            "Action not supported",
            build_response_message({"status": "unsupported", "answer": ""}),
        )

    def test_compact_debug_state_summarizes_agent_status_and_tokens(self) -> None:
        fake_session_state = SimpleNamespace(
            state={
                "status": "ready_for_response",
                "intent": "follow_up",
                "agents_passed": ["planner", "messenger"],
                "intents_passed": ["company_comparison", "follow_up"],
                "planner_prompt_tokens": 10,
                "planner_output_tokens": 5,
                "planner_total_tokens": 15,
                "messenger_prompt_tokens": 20,
                "messenger_output_tokens": 10,
                "messenger_total_tokens": 30,
                "context_window_tokens": 1000,
            }
        )

        with unittest.mock.patch.object(app.st, "session_state", fake_session_state):
            compact = compact_debug_state()

        self.assertEqual(compact["status"], "ready_for_response")
        self.assertEqual(compact["planner_tokens"]["total"], 15)
        self.assertEqual(compact["messenger_tokens"]["limit"], 1000)

    def test_fetch_model_context_length_falls_back_when_lookup_fails(self) -> None:
        with unittest.mock.patch.object(
            app,
            "get_ollama_context_length",
            side_effect=RuntimeError("offline"),
        ):
            self.assertEqual(
                app.fetch_model_context_length(),
                app.OLLAMA_CONTEXT_WINDOW_TOKENS,
            )


if __name__ == "__main__":
    unittest.main()

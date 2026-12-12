import json
import random
from datetime import datetime

from data_models.missing_data_questions import MISSING_DATA_QUESTIONS
from utils.prompts import load_prompt, render_prompt
from utils.json import parse_planner_json
from utils.tokens import update_token_usage
from workflow.state import AgentState
from llm.llm import get_llm

from workflow.state import Intent, PlannerStatus
from config.system_defaults import SEC_DEFAULT_HISTORY_YEARS

class PlannerAgent:
    """Agent responsible for extracting structured data from user queries and determining the next steps in the workflow."""

    def __init__(self, llm=None):
        self.llm = llm or get_llm()

    def get_state(
        self,
        query: str,
        current_state: AgentState | None = None,
    ) -> AgentState:
        """Returns the current state extracted by the LLM."""
        
        current_date = datetime.now().strftime("%Y-%m-%d")
        state_context = current_state or {
            "user_query": query,
            "status": "", 
            "intent": Intent.COLLECTING_INPUTS.value, 
            "tickers": [], 
            "company_names": [], 
            "economic_sector": [],
            "start_date": None, 
            "end_date": None, 
            "missing_inputs": [], 
            "follow_up_questions": [], 
            "answer": None
        }
        
        # Reset planner current-call token counters
        state_context["planner_prompt_tokens"] = 0
        state_context["planner_output_tokens"] = 0
        state_context["planner_total_tokens"] = 0
        # Preserve token limit from current state
        state_context["planner_token_limit"] = current_state.get("planner_token_limit", 40960) if current_state else 40960

        prompt = load_prompt('planner.md')
        prompt = render_prompt(
            prompt,
            today=current_date,
            query=query,
            current_state=str(self._planner_prompt_context(state_context)),
        )
        
        # DEBUG: Log the prompt being sent
        print("\n[PLANNER DEBUG] Prompt being sent to LLM:")
        print(f"  Prompt starts with: {prompt[:100]}...")
        print(f"  Prompt includes 'Output Format': {'Output Format' in prompt}")
        print(f"  Prompt includes 'Reasoning Steps': {'Reasoning Steps' in prompt}")
        
        llm_response = self.llm.invoke(prompt)
        response_content = self._response_content(llm_response)
        
        # DEBUG: Log the actual response before parsing
        print("\n[PLANNER DEBUG] LLM Response received:")
        print(f"  Query: {query[:100]}...")
        print(f"  Response length: {len(response_content)} chars")
        print(f"  Response preview: {response_content[:150]}...")
        print(f"  Contains '{{'': {'{' in response_content}")
        print(f"  Contains '}}'': {'}' in response_content}")
        
        response = parse_planner_json(response_content)
        state = AgentState(**response)
        self._preserve_token_usage(state, state_context)
        self._preserve_analysis_context(state, state_context)
        update_token_usage(state, llm_response, agent_name="planner")

        if "tickers" in state:
            state["tickers"] = self._normalize_list(state["tickers"], str_mode="upper")

        if "company_names" in state:
            state["company_names"] = self._normalize_list(state["company_names"], str_mode="cammel_case")

        if "economic_sector" in state:
            state["economic_sector"] = self._normalize_list(state["economic_sector"], str_mode="upper_case")

        if "intent" not in state:
            state["intent"] = "chat"

        if "status" not in state:
            state["status"] = "collecting_inputs"

        self._apply_default_dates(state)
        self._get_status_from_context(state)
        
        return state
    
    @staticmethod   
    def _preserve_token_usage(state: AgentState, current_state: AgentState | dict) -> None:
        state["prompt_tokens"] = current_state.get("prompt_tokens", 0)
        state["output_tokens"] = current_state.get("output_tokens", 0)
        state["total_tokens"] = current_state.get("total_tokens", 0)
        state["context_window_tokens"] = current_state.get("context_window_tokens", 0)
        state["context_memory_pct"] = current_state.get("context_memory_pct", 0.0)
        state["llm_usage_by_agent"] = current_state.get("llm_usage_by_agent", {})
        state["planner_prompt_tokens"] = current_state.get("planner_prompt_tokens", 0)
        state["planner_output_tokens"] = current_state.get("planner_output_tokens", 0)
        state["planner_total_tokens"] = current_state.get("planner_total_tokens", 0)
        state["planner_token_limit"] = current_state.get("planner_token_limit", 0)
        state["messenger_prompt_tokens"] = current_state.get("messenger_prompt_tokens", 0)
        state["messenger_output_tokens"] = current_state.get("messenger_output_tokens", 0)
        state["messenger_total_tokens"] = current_state.get("messenger_total_tokens", 0)
        state["messenger_token_limit"] = current_state.get("messenger_token_limit", 0)

    @staticmethod
    def _planner_prompt_context(state_context: AgentState | dict) -> dict:
        """Leave follow-up history out of the planner prompt to keep it small."""

        return {
            key: value
            for key, value in state_context.items()
            if key != "follow_up_history"
        }

    @staticmethod
    def _preserve_analysis_context(state: AgentState, current_state: AgentState | dict) -> None:
        """Keep the previous analysis, which the planner LLM does not echo back."""

        for key in (
            "last_report",
            "last_score",
            "last_metrics",
            "current_company",
            "follow_up_history",
        ):
            if key in current_state:
                state[key] = current_state[key]

    @staticmethod
    def _response_content(response: object) -> str:
        content = getattr(response, "content", response)
        return str(content).strip()

    @staticmethod
    def _normalize_list(value: object, str_mode: str) -> list:
        if value is None:
            return []
        
        if str_mode == "cammel_case":
            func = str.capitalize
        elif str_mode == "lower":
            func = str.lower
        elif str_mode == "upper":
            func = str.upper
        else:
            func = str.capitalize

        if isinstance(value, list):
            return [func(str(item)) for item in value if item]

        return [value]

    def _apply_default_dates(self, state: AgentState) -> None:
        intent = state.get("intent")
        if intent not in {
            "company_risk_analysis",
            "company_comparison",
            "company_overview",
        }:
            state["start_date"] = None
            state["end_date"] = None

        if not state.get("start_date") and not state.get("end_date"):
                
            last_complete_year = datetime.now().year - 1
            start_year = last_complete_year - (SEC_DEFAULT_HISTORY_YEARS - 1)
            default_start_date = f"{start_year}-01-01"

            default_end_date = f"{last_complete_year}-12-31"
            state["start_date"] = state.get("start_date") or default_start_date
            state["end_date"] = state.get("end_date") or default_end_date

            missing_inputs = state.get("missing_inputs") or []
            state["missing_inputs"] = [
                item for item in missing_inputs if item not in {"start_date", "end_date", "date_range"}
            ]

            follow_up_questions = state.get("follow_up_questions") or []
            state["follow_up_questions"] = [
                question
                for question in follow_up_questions
                if "date" not in question.lower() and "range" not in question.lower()
            ]

            if state.get("status") == "collecting_inputs" and not state["missing_inputs"]:
                state["status"] = "ready_for_pipeline"

    # TODO: Make it change status to collecting_inputs if status is done and a new
    # company analysis is requested.
    def _get_status_from_context(self, state: AgentState) -> None:
        intent = state.get("intent")

        if intent in {
            "company_risk_analysis",
            "company_comparison",
            "company_overview",
        }:
            # state["answer"] = ""
            missing_inputs = self._required_missing_inputs(state)
            follow_up_questions = self._build_follow_up_questions(state)
            state["missing_inputs"] = missing_inputs
            state["follow_up_questions"] = follow_up_questions

            if missing_inputs:
                state["status"] = "collecting_inputs"
            else:
                state["status"] = "ready_for_pipeline"
        
        elif intent in {"chat", "follow_up"}:
            state["status"] = "ready_for_response"
            state["missing_inputs"] = []
            state["follow_up_questions"] = []
          
        elif intent == "unsupported":
            state["status"] = "unsupported"
            state["missing_inputs"] = []
            state["follow_up_questions"] = []

    def _required_missing_inputs(self, state: AgentState) -> list[str]:
        
        intent = state.get("intent")
        tickers = state.get("tickers") or []
        company_names = state.get("company_names") or []
        economic_sector = state.get("economic_sector") or []
        
        missing_inputs = []
        
        if intent in ["company_risk_analysis", "company_overview"]:
            if not tickers:
                missing_inputs.append("tickers")
            
            if not company_names:
                missing_inputs.append("company")

            if not economic_sector:
                missing_inputs.append("economic_sector")

        elif intent == "company_comparison":

            if len(tickers) == 0:
                missing_inputs.append("both_tickers")
            elif len(tickers) < 2:
                missing_inputs.append("second_ticker")
            
            if len(company_names) == 0:
                missing_inputs.append("both_names")
            elif len(company_names) < 2:
                missing_inputs.append("second_name")

            if len(economic_sector) == 0:
                missing_inputs.append("both_economic_sectors")
            elif len(economic_sector) < 2:
                missing_inputs.append("second_economic_sector")

        state["missing_inputs"] = missing_inputs
            
    def _build_follow_up_questions(self, state: AgentState) -> list[str]:
        
        follow_up_questions = []

        if state["status"] not in ["chat", "unsupported", "done"]:
            follow_up_questions = [
                random.choice(MISSING_DATA_QUESTIONS[missing_input])
                for missing_input in state["missing_inputs"]
                if missing_input in MISSING_DATA_QUESTIONS
            ]

        state["follow_up_questions"] = follow_up_questions
        

    # TODO: Change place to utils if necessary into another location
    @staticmethod
    def _deduplicate(values: list[str]) -> list[str]:
        deduplicated = []
        for value in values:
            if value not in deduplicated:
                deduplicated.append(value)

        return deduplicated

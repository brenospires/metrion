import traceback

from config.system_defaults import MAX_FOLLOW_UP_TURNS
from agents.messenger import MessengerAgent
from agents.planner import PlannerAgent
from agents.researcher import ResearcherAgent
from workflow.state import AgentState


COMPANY_INTENTS = {
    "company_risk_analysis",
    "company_overview",
    "company_comparison",
}

def _track_agent(state: AgentState, agent_name: str) -> None:
    agents_passed = state.get("agents_passed", [])
    if agent_name not in agents_passed:
        agents_passed.append(agent_name)
    state["agents_passed"] = agents_passed


def _track_intent(state: AgentState) -> None:
    intent = state.get("intent")
    intents_passed = state.get("intents_passed", [])

    if intent and intent not in intents_passed:
        intents_passed.append(intent)

    state["intents_passed"] = intents_passed

def _save_completed_company_analysis(state: AgentState) -> None:
    company_names = state.get("company_names") or []
    company_metrics = state.get("company_metrics") or {}
    company_risk_scores = state.get("company_risk_scores") or {}
    answer = state.get("answer")

    state["last_report"] = answer or ""
    state["last_metrics"] = company_metrics or {}
    state["last_score"] = company_risk_scores or {}
    state["current_company"] = company_names or {}
    # A new analysis starts a new follow-up conversation.
    state["follow_up_history"] = []


def _append_follow_up_turn(state: AgentState) -> None:
    """Keep the latest follow-up question and answer, up to MAX_FOLLOW_UP_TURNS."""

    has_analysis_context = state.get("last_report") and state.get("last_metrics")
    if not has_analysis_context or not state.get("answer"):
        return

    history = list(state.get("follow_up_history") or [])
    history.append(
        {
            "question": state.get("user_query") or "",
            "answer": state["answer"],
        }
    )
    state["follow_up_history"] = history[-MAX_FOLLOW_UP_TURNS:]

def _clean_company_fields(state: AgentState) -> None:
    state["tickers"] = []
    state["company_names"] = []
    state["economic_sector"] = []
    state["start_date"] = None
    state["end_date"] = None
    state["missing_inputs"] = []
    state["follow_up_questions"] = []
    state["company_metrics"] = {}
    state["company_risk_scores"] = {}
    
def _clean_analysis_fields(state: AgentState) -> AgentState:
    
    new_state = AgentState()
    new_state["user_query"] = state.get("user_query")
    new_state["status"] = "done"
    new_state["intent"] = state.get("intent")
    new_state["answer"] = state.get("answer")
    
    return new_state
    
def get_route(state: AgentState, user_query: str) -> AgentState:
    """
    Advance the workflow by one step.

    Expected UI behavior:
    - First call with a new user query runs planner.
    - If status becomes ready_for_pipeline, call again to run researcher.
    - If status becomes ready_for_response, call again to run messenger.
    - If status becomes collecting_inputs, unsupported, or done, stop.
    """

    try:
        incoming_query = (user_query or "Tell me what the app can do.").strip()
        incoming_intent = state.get("intent")
        active_query = (state.get("user_query") or "").strip()
        status = state.get("status")
        
        print(f"\n[ROUTES DEBUG] get_route called with query: {incoming_query[:80]}...")
        print(f"  Incoming status: {status}")
        print(f"  Incoming intent: {incoming_intent}")
        print(f"  Incoming has answer: {bool(state.get('answer'))}")

        # The UI only calls again with status "done" when a new query arrives,
        # so it goes back to the planner with the previous analysis context.
        if status in ("collecting_inputs", "done"):
            print(f"\nPlanner: {status}, new query detected.\n")

            new_state = PlannerAgent().get_state(current_state=state, query=incoming_query)
            new_intent = new_state.get("intent", "unsupported")
            _track_agent(new_state, "planner")
            
            if new_intent != incoming_intent and new_intent in ["chat", "unsupported"]:
                print("AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA")
                new_state["status"] = "done"
                _clean_company_fields(new_state)
                _clean_analysis_fields(new_state)
                _track_intent(new_state.get("intent"))

            print("\n\nPlanner:\n", new_state)
            
        elif status == "ready_for_pipeline":
            print("\n\nResercher: collecting external data and computing metrics.\n")
            
            new_state = ResearcherAgent(state=state).retrieve_data()
            _track_agent(new_state, "resercher")
            _track_intent(new_state)
            print("\n\nResercher:\n", new_state)
            
        elif status == "ready_for_response":
            print("\nMessenger: generating final response.\n")

            new_state = MessengerAgent(state).generate_response()
            _track_agent(new_state, "messenger")
            _track_intent(new_state)
            
            if new_state.get("intent") == "follow_up":
                _append_follow_up_turn(new_state)

            if new_state.get("intent") in COMPANY_INTENTS:
                _save_completed_company_analysis(new_state)
                _clean_analysis_fields(new_state)
                _clean_company_fields(new_state)
                
                # After a completed company workflow, future clarifications are chat.
                new_state["intent"] = "chat"
 
            print("\n\nMessenger:\n", new_state)
            
        elif status == "unsupported" and incoming_query == active_query:
            print("\nUnsupported: user query is unsupported, returning to chat.\n")

            _clean_company_fields(state=state)
            _clean_analysis_fields(state=state)
            state["status"] = "done"
            new_state = state
        
        else:
            new_state = AgentState()
            new_state["intent"] = "chat"
            new_state["status"] = "done"
            new_state["answer"] = "I'm sorry, but I couldn't process your request. Please try again or rephrase your query."
        
        return new_state

    except Exception as exc:
        error_stack = traceback.format_exc()
        print(error_stack)

        return AgentState(
            status="unsupported",
            intent="chat",
            answer=(
                "I'm sorry, but I couldn't process your request due to an unexpected internal error. "
                "Please try again in a few moments. If the problem persists, consider rephrasing your request."
            ),
            errors=[str(exc)],

        )
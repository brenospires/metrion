
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import streamlit as st

from workflow.state import AgentState
from workflow.routes import get_route
from llm.llm import get_ollama_context_length
from config.settings import LLM_MODEL, OLLAMA_CONTEXT_WINDOW_TOKENS

PROJECT_ROOT = Path(__file__).resolve().parents[1]
PAGES_DIR = Path(__file__).resolve().parent / "pages"
FAVICON_PATH = PROJECT_ROOT / "img" / "favicon.png"
LOGO_PATH = PROJECT_ROOT / "img" / "logo.png"
STYLE_PATH = Path(__file__).resolve().parent / "style.css"

MAX_RENDERED_MESSAGES = 12
LONG_MESSAGE_CHARS = 6000

def build_initial_state(model_context_tokens: int | None = None) -> AgentState:
    token_limit = model_context_tokens or OLLAMA_CONTEXT_WINDOW_TOKENS

    return AgentState(
        status="ready_for_response",
        intent="chat",
        tickers=[],
        company_names=[],
        start_date=None,
        end_date=None,
        missing_inputs=[],
        follow_up_questions=[],
        agents_passed=[],
        intents_passed=[],
        llm_usage_by_agent={},
        prompt_tokens=0,
        output_tokens=0,
        total_tokens=0,
        context_window_tokens=token_limit,
        context_memory_pct=0.0,
        planner_prompt_tokens=0,
        planner_output_tokens=0,
        planner_total_tokens=0,
        planner_token_limit=token_limit,
        messenger_prompt_tokens=0,
        messenger_output_tokens=0,
        messenger_total_tokens=0,
        messenger_token_limit=token_limit,
        answer=None,
    )


def default_messages() -> list[dict[str, str]]:
    return [
        {
            "role": "assistant",
            "content": (
                "Hi! I'm Metrion, your financial intelligence copilot. "
                "I can analyze company risk, compare companies, provide business overviews, "
                "explain financial metrics and formulas, and answer follow-up questions about "
                "your analyses. I'm also happy to chat and help you understand financial concepts."
            ),
        }
    ]


def load_styles() -> None:
    if STYLE_PATH.exists():
        st.markdown(
            f"<style>{STYLE_PATH.read_text()}</style>",
            unsafe_allow_html=True,
        )


def fetch_model_context_length() -> int:
    try:
        context_length = get_ollama_context_length(LLM_MODEL)
        if context_length:
            return context_length
    except Exception as e:
        print(f"Warning: Could not fetch Ollama context length: {e}")

    return OLLAMA_CONTEXT_WINDOW_TOKENS


def init_session_state() -> None:
    
    if "state" not in st.session_state:
        state = AgentState()
        state["intent"] = "chat"
        state["status"] = "collecting_inputs"        

        st.session_state.state = state
        
    st.session_state.render_count = st.session_state.get("render_count", 0) + 1

    if "model_context_tokens" not in st.session_state:
        st.session_state.model_context_tokens = fetch_model_context_length()

    if "messages" not in st.session_state:
        st.session_state.messages = default_messages()

    # if "state" not in st.session_state:
    #     st.session_state.state = build_initial_state(st.session_state.model_context_tokens)

    if "show_full_debug_state" not in st.session_state:
        st.session_state.show_full_debug_state = False


def render_sidebar_shell() -> None:
    """Render only lightweight sidebar elements first."""
    with st.sidebar:
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width="stretch")

        st.markdown(
            "<p style='font-size:18px; color:gray;'>Menu</p>",
            unsafe_allow_html=True,
        )

        st.page_link("app.py", label="Chat")

        if PAGES_DIR.exists():
            for page_path in sorted(PAGES_DIR.glob("*.py")):
                page_name = page_path.stem.replace("_", " ").title()
                st.page_link(f"pages/{page_path.name}", label=page_name)

        st.divider()

        st.caption("Local LLM")
        st.code(LLM_MODEL, language=None)

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = default_messages()
            st.session_state.state = build_initial_state(st.session_state.model_context_tokens)
            st.rerun()

        st.divider()

        st.markdown(
            "<p style='font-size:18px; color:gray;'>Debug</p>",
            unsafe_allow_html=True,
        )

        st.caption("Render count")
        st.session_state.render_count_container = st.empty()

        st.caption("Agents passed")
        st.session_state.agents_passed_container = st.empty()

        st.caption("Intents passed")
        st.session_state.intents_passed_container = st.empty()

        st.caption("Agent token usage")
        st.session_state.planner_tokens_container = st.empty()
        st.session_state.messenger_tokens_container = st.empty()

        st.caption("Current state:")
        st.session_state.show_full_debug_state = st.checkbox(
            "Show full state",
            value=st.session_state.show_full_debug_state,
        )

        st.session_state.debug_json_container = st.empty()

        # Render compact diagnostics immediately.
        update_sidebar_diagnostics(expanded=False)


def update_sidebar_diagnostics(expanded: bool = False) -> None:
    status = st.session_state.state.get("status", "unsupported")
    
    agents_passed = st.session_state.state.get("agents_passed") or []
    intents_passed = st.session_state.state.get("intents_passed") or []

    if status in ["ready_for_pipeline", "ready_for_response"]:
        planner_prompt_tokens = st.session_state.state.get("planner_prompt_tokens", 0)
        planner_output_tokens = st.session_state.state.get("planner_output_tokens", 0)
        planner_total_tokens = planner_prompt_tokens + planner_output_tokens

        messenger_prompt_tokens = st.session_state.state.get("messenger_prompt_tokens", 0)
        messenger_output_tokens = st.session_state.state.get("messenger_output_tokens", 0)
        messenger_total_tokens = messenger_prompt_tokens + messenger_output_tokens

        model_token_limit = (
            st.session_state.state.get("context_window_tokens")
            or OLLAMA_CONTEXT_WINDOW_TOKENS
        )

        planner_usage_pct = (
            planner_total_tokens / model_token_limit * 100
            if model_token_limit > 0
            else 0.0
        )
        
        messenger_usage_pct = (
            messenger_total_tokens / model_token_limit * 100
            if model_token_limit > 0
            else 0.0
        )

        update_usage = True
    else:
        update_usage = False


    st.session_state.render_count_container.write(st.session_state.render_count)

    st.session_state.agents_passed_container.write(
        " -> ".join(agents_passed) if agents_passed else "None"
    )

    st.session_state.intents_passed_container.write(
        " -> ".join(intents_passed) if intents_passed else "None"
    )

    if update_usage:
        st.session_state.planner_tokens_container.progress(
            min(planner_usage_pct / 100, 1.0),
            text=(
                f"Planner: {planner_total_tokens:,} / {model_token_limit:,} "
                f"(P: {planner_prompt_tokens:,} | O: {planner_output_tokens:,})"
            ),
        )

        st.session_state.messenger_tokens_container.progress(
            min(messenger_usage_pct / 100, 1.0),
            text=(
                f"Messenger: {messenger_total_tokens:,} / {model_token_limit:,} "
                f"(P: {messenger_prompt_tokens:,} | O: {messenger_output_tokens:,})"
            ),
        )

    if st.session_state.get("show_full_debug_state"):
        # Full state can be expensive. Keep it collapsed and only render when requested.
        with st.session_state.debug_json_container.container():
            with st.expander("Full state", expanded=False):
                st.json(st.session_state.state, expanded=expanded)
    else:
        st.session_state.debug_json_container.json(
            compact_debug_state(),
            expanded=expanded,
        )


def compact_debug_state() -> dict:
    state = st.session_state.state
    
    return {
        "status": state.get("status"),
        "intent": state.get("intent"),
        "tickers": state.get("tickers", []),
        "company_names": state.get("company_names", []),
        "economic_sector": state.get("economic_sector", []),
        "start_date": state.get("start_date"),
        "end_date": state.get("end_date"),
        "agents_passed": state.get("agents_passed", []),
        "intents_passed": state.get("intents_passed", []),
        "answer_chars": len(state.get("answer") or "")
    }


def render_chat_history() -> None:
    
    messages = st.session_state.messages[-MAX_RENDERED_MESSAGES:]

    if len(st.session_state.messages) > len(messages):
        hidden_count = len(st.session_state.messages) - len(messages)
        st.caption(
            f"Showing the last {len(messages)} messages. "
            f"{hidden_count} older messages hidden."
        )

    newest_visible_index = len(messages) - 1

    for index, message in enumerate(messages):
        with st.chat_message(message["role"]):
            content = message["content"]

            is_older_long_assistant_message = (
                message["role"] == "assistant"
                and index < newest_visible_index
                and len(content) > LONG_MESSAGE_CHARS
            )

            if is_older_long_assistant_message:
                with st.expander("Show earlier long response", expanded=False):
                    st.markdown(content)
            else:
                st.markdown(content)


def build_response_message(state: AgentState) -> str:
    answer = state.get("answer") or ""
    status = state.get("status")

    if answer:
        return answer

    if status == "collecting_inputs":
        follow_up_questions = state.get("follow_up_questions") or []

        if follow_up_questions:
            questions_text = "\n".join(f"- {q}" for q in follow_up_questions)
            answer = (
                "I need more information to proceed. "
                "Please answer the following questions:\n"
                f"{questions_text}"
            )
        else:
            answer = "I need more information to proceed."

    elif status == "ready_for_pipeline":
        answer = "Gathering data for your request..."

    elif status == "ready_for_response":
        answer = "The request is ready for analysis, but no report response was generated yet."

    elif status == "unsupported" and not answer:
        answer = (
            "Action not supported. I can help with company financial-risk analysis, "
            "company comparisons, and company overviews."
        )

    else:
        answer = "I couldn't generate a response for your request. Please try rephrasing your question."

    return answer

def get_status_message():
    status = st.session_state.state.get("status", "collecting_inputs")

    if status == "collecting_inputs":
        text = "Translating human into finance..."
    elif status == "ready_for_pipeline":
        text = "Digging through balance sheets and annual reports..."
    elif status == "ready_for_response":
        text = "Translating accountant into human..."
    else:
        text = "Wrapping things up nicely..."

    return text

def main() -> None:
    st.set_page_config(
        page_title="Financial Risk Copilot",
        page_icon=str(FAVICON_PATH),
        layout="wide",
        initial_sidebar_state="expanded",
    )

    load_styles()
    init_session_state()
    
    # Lightweight UI first.
    render_sidebar_shell()

    st.title("Chat with Metrion")
    render_chat_history()

    user_query = st.chat_input("Ask about a company's financial risk")

    if user_query:

        if user_query != st.session_state.state.get("user_query"):
            st.session_state.state["user_query"] = user_query
            st.session_state.messages.append({"role": "user", "content": user_query})

        with st.chat_message("user"):
            st.markdown(user_query)

        text = get_status_message()

        with st.chat_message("assistant"):
            status_box = st.empty()

        with status_box:
            with st.status(text) as status_placeholder:
                
                while True:
                    st.session_state.state = get_route(state=st.session_state.state, user_query=user_query)
                    new_status = st.session_state.state.get("status", "collecting_inputs")            
                    
                    text = get_status_message()
                    status_placeholder.update(label=text)
                    
                    # Update debug/sidebar after the answer is already visible.
                    update_sidebar_diagnostics(expanded=False)

                    if new_status in ["collecting_inputs", "done", "unsupported"]:
                        break
            
        status_box.empty()
        response = build_response_message(st.session_state.state)
        
        st.markdown(response)
        st.session_state.messages.append({"role": "assistant", "content": response})
        
        
if __name__ == "__main__":
    main()
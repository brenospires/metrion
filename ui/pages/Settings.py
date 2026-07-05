"""Streamlit Settings page for editing supported .env values."""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[2]))

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PAGES_DIR = PROJECT_ROOT / "ui" / "pages"
LOGO_PATH = PROJECT_ROOT / "img" / "logo.png"

from config.env_file import (
    ENV_PATH,
    INVESTMENT_PROFILE_OPTIONS,
    read_supported_env_values,
    write_supported_env_values,
)


TEXT_FIELD_LABELS = {
    "FRED_API_KEY": "FRED API Key",
    "SEC_USER_AGENT": "SEC User Agent",
    "SEC_REQUEST_DELAY_SECONDS": "SEC Request Delay Seconds",
    "SEC_REQUEST_TIMEOUT_SECONDS": "SEC Request Timeout Seconds",
    "LLM_MODEL": "LLM Model",
}

def render_sidebar() -> None:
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


def render_settings_page() -> None:
    st.title("Settings")
    st.write(
        "These values configure external services and application behavior. "
        "Changes are saved to the local .env file."
    )

    try:
        values = read_supported_env_values(ENV_PATH)
    except OSError as error:
        st.error(f"Could not read .env file: {error}")
        values = {}

    updated_values = {}
    for key, label in TEXT_FIELD_LABELS.items():
        updated_values[key] = st.text_input(label, value=values.get(key, ""))

    current_profile = values.get("INVESTMENT_PROFILE", INVESTMENT_PROFILE_OPTIONS[0])
    if current_profile not in INVESTMENT_PROFILE_OPTIONS:
        current_profile = INVESTMENT_PROFILE_OPTIONS[0]

    updated_values["INVESTMENT_PROFILE"] = st.selectbox(
        "Investment Profile",
        options=INVESTMENT_PROFILE_OPTIONS,
        index=INVESTMENT_PROFILE_OPTIONS.index(current_profile),
    )

    if st.button("Save Settings"):
        try:
            write_supported_env_values(updated_values, ENV_PATH)
        except OSError as error:
            st.error(f"Could not write .env file: {error}")
            return

        st.success("Settings saved successfully.")


def main() -> None:
    st.set_page_config(
        page_title="Settings",
        page_icon=str(LOGO_PATH),
        layout="wide",
        initial_sidebar_state="expanded",
    )

    render_sidebar()
    render_settings_page()


if __name__ == "__main__":
    main()

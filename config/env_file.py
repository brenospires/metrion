"""Read and update supported application settings in the local .env file."""

from pathlib import Path
import re

from dotenv import dotenv_values


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = PROJECT_ROOT / ".env"
INVESTMENT_PROFILE_OPTIONS = ("CONSERVATIVE", "MODERATE", "AGGRESSIVE")

SUPPORTED_ENV_DEFAULTS = {
    "FRED_API_KEY": "",
    "SEC_USER_AGENT": "",
    "SEC_REQUEST_DELAY_SECONDS": "0.2",
    "SEC_REQUEST_TIMEOUT_SECONDS": "30",
    "LLM_MODEL": "qwen2.5-coder:7b",
    "INVESTMENT_PROFILE": "CONSERVATIVE",
}
SUPPORTED_ENV_KEYS = tuple(SUPPORTED_ENV_DEFAULTS)

_ENV_ASSIGNMENT_PATTERN = re.compile(
    r"^(?P<prefix>\s*(?:export\s+)?)"
    r"(?P<key>[A-Za-z_][A-Za-z0-9_]*)"
    r"(?P<separator>\s*=\s*)"
    r"(?P<value>.*)$"
)


def read_supported_env_values(env_path: str | Path = ENV_PATH) -> dict[str, str]:
    """Return supported .env values, using defaults for missing keys."""

    path = Path(env_path)
    values = dict(SUPPORTED_ENV_DEFAULTS)

    if not path.exists():
        return values

    parsed_values = dotenv_values(path)
    for key in SUPPORTED_ENV_KEYS:
        value = parsed_values.get(key)
        if value is not None:
            values[key] = value

    investment_profile = values["INVESTMENT_PROFILE"].upper()
    if investment_profile not in INVESTMENT_PROFILE_OPTIONS:
        investment_profile = "CONSERVATIVE"
    values["INVESTMENT_PROFILE"] = investment_profile

    return values


def write_supported_env_values(
    updates: dict[str, str],
    env_path: str | Path = ENV_PATH,
) -> None:
    """Write supported .env values while preserving unrelated entries."""

    path = Path(env_path)
    supported_updates = {
        key: str(updates[key])
        for key in SUPPORTED_ENV_KEYS
        if key in updates
    }

    lines = (
        path.read_text(encoding="utf-8").splitlines(keepends=True)
        if path.exists()
        else []
    )
    seen_keys = set()
    updated_lines = []

    for line in lines:
        match = _ENV_ASSIGNMENT_PATTERN.match(line.rstrip("\r\n"))
        if match is None:
            updated_lines.append(line)
            continue

        key = match.group("key")
        if key not in supported_updates:
            updated_lines.append(line)
            continue

        newline = _line_ending(line)
        updated_lines.append(
            f"{match.group('prefix')}{key}{match.group('separator')}"
            f"{_format_env_value(supported_updates[key])}{newline}"
        )
        seen_keys.add(key)

    missing_keys = [
        key
        for key in SUPPORTED_ENV_KEYS
        if key in supported_updates and key not in seen_keys
    ]
    if missing_keys and updated_lines and not updated_lines[-1].endswith(("\n", "\r")):
        updated_lines[-1] = f"{updated_lines[-1]}\n"

    for key in missing_keys:
        updated_lines.append(f"{key}={_format_env_value(supported_updates[key])}\n")

    path.write_text("".join(updated_lines), encoding="utf-8")


def _format_env_value(value: str) -> str:
    if value == "":
        return ""

    if any(character.isspace() for character in value) or "#" in value or '"' in value:
        escaped_value = value.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{escaped_value}"'

    return value


def _line_ending(line: str) -> str:
    if line.endswith("\r\n"):
        return "\r\n"
    if line.endswith("\n"):
        return "\n"

    return ""

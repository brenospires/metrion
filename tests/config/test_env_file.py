import tempfile
import unittest
from pathlib import Path

from config.env_file import (
    read_supported_env_values,
    write_supported_env_values,
)


class TestEnvFileSettings(unittest.TestCase):
    def test_read_supported_env_values_uses_defaults_for_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"

            values = read_supported_env_values(env_path)

        self.assertEqual(values["FRED_API_KEY"], "")
        self.assertEqual(values["SEC_REQUEST_DELAY_SECONDS"], "0.2")
        self.assertEqual(values["INVESTMENT_PROFILE"], "CONSERVATIVE")

    def test_read_supported_env_values_normalizes_invalid_investment_profile(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"
            env_path.write_text("INVESTMENT_PROFILE=invalid\n", encoding="utf-8")

            values = read_supported_env_values(env_path)

        self.assertEqual(values["INVESTMENT_PROFILE"], "CONSERVATIVE")

    def test_write_supported_env_values_preserves_unrelated_entries_and_order(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"
            env_path.write_text(
                "\n".join(
                    [
                        "# local settings",
                        "UNRELATED=value",
                        "FRED_API_KEY=old",
                        'SEC_USER_AGENT="old agent"',
                        "",
                    ]
                ),
                encoding="utf-8",
            )

            write_supported_env_values(
                {
                    "FRED_API_KEY": "new",
                    "SEC_USER_AGENT": "financial-risk-copilot user@example.com",
                    "LLM_MODEL": "qwen3:8b",
                    "UNRELATED": "ignored",
                },
                env_path,
            )

            content = env_path.read_text(encoding="utf-8")

        self.assertIn("# local settings\nUNRELATED=value\nFRED_API_KEY=new", content)
        self.assertIn(
            'SEC_USER_AGENT="financial-risk-copilot user@example.com"',
            content,
        )
        self.assertIn("LLM_MODEL=qwen3:8b\n", content)
        self.assertNotIn("UNRELATED=ignored", content)

    def test_write_supported_env_values_creates_missing_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            env_path = Path(temp_dir) / ".env"

            write_supported_env_values(
                {
                    "SEC_REQUEST_DELAY_SECONDS": "0.5",
                    "INVESTMENT_PROFILE": "AGGRESSIVE",
                },
                env_path,
            )

            content = env_path.read_text(encoding="utf-8")

        self.assertEqual(
            content,
            "SEC_REQUEST_DELAY_SECONDS=0.5\nINVESTMENT_PROFILE=AGGRESSIVE\n",
        )


if __name__ == "__main__":
    unittest.main()


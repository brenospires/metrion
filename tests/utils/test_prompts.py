import tempfile
import unittest
from pathlib import Path

from utils.prompts import load_prompt, render_prompt


class TestPrompts(unittest.TestCase):
    def test_load_prompt_reads_file_and_strips_outer_whitespace(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            prompt_dir = Path(temp_dir)
            (prompt_dir / "sample.md").write_text("  Hello {name}\n", encoding="utf-8")

            self.assertEqual(load_prompt("sample.md", prompts_dir=prompt_dir), "Hello {name}")

    def test_render_prompt_raises_for_missing_placeholder(self) -> None:
        with self.assertRaises(KeyError):
            render_prompt("Hello {name} from {company}", name="Metrion")

    def test_render_prompt_formats_supplied_values(self) -> None:
        rendered = render_prompt("Hello {name}", name="Metrion")

        self.assertEqual(rendered, "Hello Metrion")


if __name__ == "__main__":
    unittest.main()


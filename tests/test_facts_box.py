"""The model prompt holds the TODAY line, a names list and the verified facts with IDs: no older facts summary."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

try:
    import app
except ImportError:  # boto3 missing
    app = None

BACKEND = os.path.join(os.path.dirname(__file__), "..", "backend")


@unittest.skipIf(app is None, "boto3 missing")
class TestPromptHasNoFactsBox(unittest.TestCase):
    PROMPT = app.system_prompt("en", dt.date(2026, 12, 6)) if app else ""

    def test_file_is_gone(self):
        self.assertFalse(os.path.exists(os.path.join(BACKEND, "facts_box.md")))
        self.assertFalse(hasattr(app, "FACTS_TEMPLATE"))

    def test_old_box_text_is_not_sent(self):
        for text in ("facts box", "This box only routes you", "{{TODAY}}", "WHERE THE LAW IS",
                     "Do not mention EIS contributions"):
            self.assertNotIn(text, self.PROMPT)

    def test_today_line_and_names_are_injected(self):
        self.assertIn("Today's date is 6 Dec 2026.", self.PROMPT)
        self.assertIn("Akta Kerja 1955", self.PROMPT)
        self.assertNotIn("{MALAY_NAMES}", self.PROMPT)

    def test_verified_facts_with_ids_are_injected(self):
        self.assertIn("[EMP-31]", self.PROMPT)
        self.assertIn("ADDITIONAL VERIFIED FACTS", self.PROMPT)

    def test_names_hold_no_law(self):
        self.assertNotRegex(app.MALAY_NAMES, r"(?i)\b(days|hours|within|must|deadline)\b")


if __name__ == "__main__":
    unittest.main()

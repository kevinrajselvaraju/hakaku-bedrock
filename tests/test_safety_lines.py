"""The answer itself must carry the emergency lines, even when the law is "not covered"."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import app  # noqa: E402


class TestSafetyLines(unittest.TestCase):
    def test_sexual_assault_gets_999_hospital_and_police(self):
        for text, lang in (("I was raped last night", "en"), ("Saya dirogol", "ms"), ("我被强奸了", "zh")):
            out = app.safety_lines(text, lang)
            self.assertIn("999", out, text)
            self.assertIn(app.AFTER_ASSAULT[lang], out, text)

    def test_abuse_gets_talian_kasih(self):
        self.assertIn("15999", app.safety_lines("My husband hits me", "en"))

    def test_ordinary_problems_get_nothing(self):
        for text in ("My employer has not paid my salary", "I bought grapes that were rotten",
                     "My landlord refuses to return my deposit"):
            self.assertEqual(app.safety_lines(text, "en"), "", text)

    def test_old_penalty_rule_is_in_the_prompt(self):
        self.assertIn("Never state a prison term", app.system_prompt("en", app.deadlines.today_myt(), []))


if __name__ == "__main__":
    unittest.main()

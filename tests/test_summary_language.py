import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import app  # noqa: E402


class SummaryLanguage(unittest.TestCase):
    def test_english_is_not_taken_for_a_chinese_or_tamil_reply(self):
        for lang in ("zh", "ta"):
            self.assertIsNone(app.REPLY_SCRIPT[lang].search("This looks like a scam. Call 997 now."))
            self.assertIsNotNone(app.REPLY_SCRIPT[lang].search(app.SUMMARY_FALLBACK[lang]))

    def test_the_answer_builder_uses_the_fallback(self):
        with open(app.__file__, encoding="utf-8") as f:
            self.assertIn('data["triage"] = SUMMARY_FALLBACK[lang]', f.read())


if __name__ == "__main__":
    unittest.main()

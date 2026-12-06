"""Letters have no gaps in round brackets and no ISO dates; one evidence checklist replaces two lists."""
import datetime as dt
import glob
import os
import re
import unittest

from support import ask, model_answer

ROOT = os.path.join(os.path.dirname(__file__), "..")
TODAY = dt.date(2026, 12, 6)
BAD_LETTER = (
    "Dear [OTHER PARTY],\n\nI worked for you as (job title). My wages for (period) have not been paid. "
    "The unpaid amount is (amount). My employment ended on 2026-11-16. Please reply by (date 7 days from today).\n\n[NAME]")


class TestLetters(unittest.TestCase):
    def test_templates_use_square_brackets_only_and_the_page_knows_each_one(self):
        with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
            page = f.read()
        known = set(re.findall(r"'([A-Z][A-Z ]+)':'", " ".join(re.findall(r"ph:\{[^}]*\}", page))))
        self.assertGreaterEqual(len(re.findall(r"ph:\{", page)), 4)
        for path in glob.glob(os.path.join(ROOT, "backend", "templates", "*.md")):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            name = os.path.basename(path)
            self.assertNotRegex(text, r"\([^()]*[a-z][^()]*\)", name)  # no guidance in round brackets
            for key in re.findall(r"\[([A-Z][A-Z ]+)\]", text):
                self.assertIn(key, known | {"NAME", "ADDRESS", "DATE"}, f"{name}: {key}")

    def test_every_language_labels_the_new_builder_fields(self):
        with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
            page = f.read()
        blocks = re.findall(r"ph:\{[^}]*\}", page)
        self.assertEqual(len(blocks), 4)
        for b in blocks:
            for key in ("SALARY PERIOD", "AMOUNT RM", "JOB TITLE", "REPLY BY"):
                self.assertIn("'%s':" % key, b)

    def test_finish_turns_round_gaps_into_placeholders_and_computes_the_reply_date(self):
        import letters
        out = letters.finish(BAD_LETTER, TODAY, "en")
        self.assertNotRegex(out, r"\([^()]*\)")
        for key in ("[JOB TITLE]", "[SALARY PERIOD]", "[AMOUNT RM]"):
            self.assertIn(key, out)
        self.assertIn("13 Dec 2026", out)
        self.assertEqual(letters.finish("Reply by [REPLY BY].", TODAY, "ms"), "Reply by 13 Dis 2026.")

    def test_handler_letter_has_no_round_gap_and_no_iso_date(self):
        try:
            import app  # noqa: F401
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        r = ask("I was fired and my employer has not paid my last salary.", model_answer(letter=BAD_LETTER), exact_date="2026-11-16")
        self.assertNotRegex(r["letter"], r"\([^()]*\)")
        self.assertNotRegex(r["letter"], r"\d{4}-\d{2}-\d{2}")
        self.assertIn("16 Nov 2026", r["letter"])
        self.assertIn("13 Dec 2026", r["letter"])

    def test_the_prompt_tells_the_model_not_to_use_round_brackets(self):
        import letters
        text = letters.instruction("work", "I was fired and have not been paid my salary", "en")
        self.assertIn("Never write a gap in round brackets", text)
        self.assertIn("[REPLY BY]", text)


class TestEvidence(unittest.TestCase):
    def test_fixed_items_first_then_only_new_model_items(self):
        import intake
        fixed = ["Employment contract or offer letter", "Recent payslips", "Bank statements showing payments"]
        extra = ["All payslips for the final pay period", "Bank statements", "Messages from your employer", "Photos of the workplace"]
        got = intake.evidence(fixed, extra, "en")
        self.assertEqual(got[:3], fixed)
        self.assertEqual(got[3:], ["Messages from your employer", "Photos of the workplace"])

    def test_chinese_lines_are_compared_by_character(self):
        import intake
        self.assertTrue(intake.similar("工资单", "最近的工资单", "zh"))
        self.assertFalse(intake.similar("工资单", "雇佣合同", "zh"))

    def test_page_shows_one_checklist(self):
        with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
            page = f.read()
        self.assertNotIn('id="docs"', page)
        self.assertNotIn("Prepare these</h2>", page)
        self.assertIn("showReady(d.evidence||d.checklist)", page)
        self.assertEqual(len(re.findall(r"readyTitle:'(?:Evidence checklist|Senarai semak bukti|证据清单|சான்று சரிபார்ப்புப் பட்டியல்)'", page)), 4)

    def test_answers_carry_the_merged_list(self):
        try:
            import app  # noqa: F401
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        r = ask("I was fired and my employer has not paid my last salary.", model_answer(documents=["Recent payslips", "A diary of what was said"]),
                exact_date="2026-11-16")
        self.assertEqual(r["evidence"][:len(r["checklist"])], r["checklist"])
        self.assertIn("A diary of what was said", r["evidence"])
        self.assertEqual(sum("payslips" in x.lower() for x in r["evidence"]), 1)


if __name__ == "__main__":
    unittest.main()

import datetime
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import letters as L  # noqa: E402

try:
    import app
except ModuleNotFoundError:  # boto3 not installed
    app = None

NAMES = ["unpaid_wages", "dismissal_reasons", "deposit_refund", "consumer_refund",
         "pdpa_access", "legal_aid", "complaint_cover"]
ALLOWED = {"[NAME]", "[IC NUMBER]", "[ADDRESS]", "[DATE]", "[OTHER PARTY]"}


class TestTemplates(unittest.TestCase):
    def test_each_template_exists_in_both_languages_with_the_same_placeholders(self):
        for name in NAMES:
            found = {lang: set(re.findall(r"\[[^\]]+\]", L.load(name, lang))) for lang in ("en", "ms")}
            self.assertEqual(found["en"], found["ms"], name)
            self.assertTrue(ALLOWED <= found["en"] or name in ("complaint_cover",) or ALLOWED - {"[IC NUMBER]"} <= found["en"], name)
            self.assertNotIn("(", re.sub(r"\([a-c]\) |\(Jabatan[^)]*\)", "", L.load(name, "en")), name)

    def test_templates_state_no_sections_limits_or_amounts(self):
        for name in NAMES:
            for lang in ("en", "ms"):
                text = re.sub(r"\[[^\]]+\]", "", L.load(name, lang)).replace("Act 2010", "").replace("Peribadi 2010", "")
                text = text.replace("{FACTS}", "").replace("{LAW}", "").replace("s.k.:", "").replace("ACT 2010", "").replace("PERIBADI 2010", "")
                self.assertNotRegex(text, r"\d|\bs\.|\b[Ss]ection\b|\bSeksyen\b|\bRM\b", f"{name}.{lang}")

    def test_pick(self):
        cases = [("work", "I was fired and not paid my salary", "unpaid_wages"),
                 ("work", "I was dismissed yesterday", "dismissal_reasons"),
                 ("renting", "My landlord kept my deposit", "deposit_refund"),
                 ("renting", "My landlord changed the locks", "complaint_cover"),
                 ("consumer", "The phone is broken", "consumer_refund"),
                 ("privacy", "A company leaked my data", "pdpa_access"),
                 ("police", "My brother was arrested", "legal_aid"),
                 ("unsure", "Saya dipecat semalam", "dismissal_reasons"),
                 ("scam", "Money was taken from my account", "complaint_cover")]
        for area, text, want in cases:
            self.assertEqual(L.pick(area, text), want, text)

    def test_every_letter_is_formal_and_has_many_paragraphs(self):
        for name in NAMES:
            for lang, opening, closing in (("en", "Dear Sir/Madam,", "Yours faithfully,"), ("ms", "Tuan/Puan,", "Yang benar,")):
                with self.subTest(f"{name}.{lang}"):
                    text = L.load(name, lang)
                    self.assertIn(opening, text)
                    self.assertIn(closing, text)
                    self.assertGreaterEqual(len(re.findall(r"^(?:\?\? )?#\. ", text, re.M)), 6)

    def test_the_letter_names_the_law_and_never_repeats_advice_to_the_person(self):
        data = {"rights": [{"text": "If you were dismissed, you may file.", "fact_ids": ["EMP-28"]}],
                "sources": [{"id": "EMP-28", "title": "Industrial Relations Act 1967 s.20(1)"}], "agency": {}, "documents": []}
        for lang in ("en", "ms"):
            out = L.build("dismissal_reasons", "", data, datetime.date(2026, 12, 17), lang)
            self.assertIn("Industrial Relations Act 1967 s.20(1)", out)
            self.assertNotIn("you may", out)
            self.assertNotIn("[AGENCY NAME]", out)

    def test_the_built_letter_has_no_markers_and_numbers_without_gaps(self):
        data = {"rights": [], "sources": [], "agency": {}, "documents": []}
        for name in NAMES:
            for lang in ("en", "ms"):
                with self.subTest(f"{name}.{lang}"):
                    out = L.build(name, "", data, datetime.date(2026, 12, 17), lang)
                    self.assertNotRegex(out, r"\?\?|#\.|\{")
                    numbers = [int(n) for n in re.findall(r"^(\d+)\. ", out, re.M)]
                    self.assertEqual(numbers, list(range(1, len(numbers) + 1)))


if __name__ == "__main__":
    unittest.main()

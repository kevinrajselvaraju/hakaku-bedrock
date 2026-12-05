import glob
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import factsload as F  # noqa: E402

try:
    import app
except ModuleNotFoundError:  # boto3 not installed
    app = None


class TestFactIndex(unittest.TestCase):
    def setUp(self):
        self.index = F.load_index()

    def test_every_entry_has_an_official_link_and_date(self):
        self.assertGreater(len(self.index), 80)
        for fact_id, fact in self.index.items():
            self.assertTrue(fact["source_url"].startswith("https://"), fact_id)
            self.assertTrue(fact["act"] and fact["text"], fact_id)
            self.assertRegex(fact["verified_on"], r"^2026-\d\d-\d\d$", fact_id)

    def test_every_source_link_is_listed_in_its_file(self):
        for path in glob.glob(os.path.join(F.FACTS_DIR, "*.md")):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            plain = re.sub(r"<!--.*?-->", "", text, flags=re.S)
            for url in re.findall(r"<!--\s*src:[^|]+\|\s*(\S+)\s*-->", text):
                self.assertIn(url, plain, os.path.basename(path))

    def test_every_fact_under_a_source_marker_has_an_id(self):
        # Known exceptions: two team notes, and one Sabah and one Sarawak line sourced to news reports that
        # still need an official source before they can be given an ID.
        for path in glob.glob(os.path.join(F.FACTS_DIR, "*.md")):
            with open(path, encoding="utf-8") as f:
                text = F.strip_unverified(f.read())
            marked = False
            for row in text.splitlines():
                if "<!-- src:" in row:
                    marked = True
                elif row.startswith("#"):
                    marked = False
                elif marked and row.startswith("- ") and not row.startswith(("- Check before using", "- Do NOT state", "- The 2025 amendments to the Sabah", "- A1754 says")):
                    self.assertRegex(row, r"^- \[[A-Z]+-\d+\] ", os.path.basename(path))

    def test_every_entry_names_its_file(self):
        self.assertTrue(all(f["file"].endswith(".md") for f in self.index.values()))

    def test_unverified_entries_have_no_id(self):
        for fid, fact in self.index.items():
            if not fid.startswith(("SCL-", "CHD-")) and fid != "CON-16":  # RM5,000 is verified only for small claims, Child Act fines and the CON-16 daily fine
                self.assertNotIn("RM5,000", fact["text"], fid)

    def test_prompt_text_shows_ids_but_not_source_comments(self):
        text = F.load_verified()
        self.assertIn("[CON-1]", text)
        self.assertNotIn("<!--", text)


@unittest.skipIf(app is None, "boto3 not installed")
class TestCitations(unittest.TestCase):
    def answer(self, *ids, **extra):
        return app.clean(dict({"rights": [{"text": "A right.", "fact_ids": [i]} for i in ids],
                               "action_plan": [{"step": "Do", "detail": "It"}]}, **extra))

    def test_valid_citation_returns_its_source(self):
        out = self.answer("CON-1", law_refs=["CON-1", "Made Up Act s.1"])
        self.assertFalse(out["low_confidence"])
        self.assertEqual([x["id"] for x in out["sources"]], ["CON-1"])
        self.assertEqual(set(out["sources"][0]), {"id", "title", "url", "verified_on"})
        self.assertEqual(out["law_refs"], ["Consumer Protection Act 1999 s.98(1)"])
        self.assertRegex(out["facts_checked"], r"^2026-\d\d-\d\d$")

    def test_invented_or_missing_citation_is_dropped_and_flagged(self):
        out = self.answer("CON-1", "XYZ-99", "")
        self.assertEqual([r["fact_ids"] for r in out["rights"]], [["CON-1"], [], []])
        self.assertTrue(out["low_confidence"])

    def test_invented_phone_numbers_and_links_are_removed(self):
        out = self.answer("CON-1", triage="Call 03-1234 5678 or 15432, see www.fake-help.com.my.",
                          letter="Phone 012-345 6789. IC 900101-01-1234. Paid RM1,300 on 2026-11-15.")
        for invented in ("1234 5678", "fake-help", "012-345"):
            self.assertNotIn(invented, out["triage"] + out["letter"])
        for kept in ("900101-01-1234", "RM1,300", "2026-11-15"):
            self.assertIn(kept, out["letter"])

    def test_numbers_and_links_from_the_facts_are_kept(self):
        text = "Call 997 or 999 now. See https://lom.agc.gov.my."
        self.assertEqual(self.answer("CON-1", triage=text)["triage"], text)
        self.assertEqual(self.answer("CON-1", triage="Hotline 15432.")["triage"], "Hotline ______.")

    def test_answer_without_rights_is_rejected(self):
        with self.assertRaises(ValueError):
            self.answer()

    def test_reads_the_tool_call(self):
        block = {"toolUse": {"name": "give_answer", "input": {"a": 1}}}
        self.assertEqual(app.tool_input({"output": {"message": {"content": [{"text": "x"}, block]}}}), {"a": 1})
        with self.assertRaises(ValueError):
            app.tool_input({"output": {"message": {"content": [{"text": "x"}]}}})

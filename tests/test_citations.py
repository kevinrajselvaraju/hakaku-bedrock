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

    def test_unverified_entries_have_no_id(self):
        for fid, fact in self.index.items():
            if not fid.startswith(("SCL-", "CHD-")):  # RM5,000 is verified only for small claims and Child Act fines
                self.assertNotIn("RM5,000", fact["text"], fid)

    def test_prompt_text_shows_ids_but_not_source_comments(self):
        text = F.load_verified()
        self.assertIn("[CON-1]", text)
        self.assertNotIn("<!--", text)


@unittest.skipIf(app is None, "boto3 not installed")
class TestCitations(unittest.TestCase):
    def answer(self, *ids):
        return app.clean({"rights": [{"text": "A right.", "fact_id": i} for i in ids],
                          "action_plan": [{"step": "Do", "detail": "It"}]})

    def test_valid_citation_returns_its_source(self):
        out = self.answer("CON-1")
        self.assertFalse(out["low_confidence"])
        self.assertEqual(list(out["sources"]), ["CON-1"])
        self.assertNotIn("text", out["sources"]["CON-1"])

    def test_invented_or_missing_citation_is_dropped_and_flagged(self):
        out = self.answer("CON-1", "XYZ-99", "")
        self.assertEqual([r["fact_id"] for r in out["rights"]], ["CON-1", "", ""])
        self.assertTrue(out["low_confidence"])

    def test_answer_without_rights_is_rejected(self):
        with self.assertRaises(ValueError):
            self.answer()

    def test_reads_the_tool_call(self):
        block = {"toolUse": {"name": "give_answer", "input": {"a": 1}}}
        self.assertEqual(app.tool_input({"output": {"message": {"content": [{"text": "x"}, block]}}}), {"a": 1})
        with self.assertRaises(ValueError):
            app.tool_input({"output": {"message": {"content": [{"text": "x"}]}}})

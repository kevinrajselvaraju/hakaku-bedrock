"""Boundary surveys and licensed land surveyors (Act 458): facts and the topic rule in backend/rules/."""
import os
import re
import sys
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import factsload as F  # noqa: E402

TODAY = date(2026, 12, 6)


class TestBoundariesSurveyors(unittest.TestCase):
    def setUp(self):
        self.idx = F.load_index()

    def test_facts_citable_and_exact(self):
        ids = [k for k in self.idx if k.startswith("LSV-")]
        self.assertEqual(len(ids), 13)
        for k in ids:
            self.assertTrue(self.idx[k]["source_url"].startswith("https://lom.agc.gov.my/"), k)
            self.assertEqual(self.idx[k]["verified_on"], "2026-12-06", k)
        self.assertIn("twelve months", self.idx["LSV-8"]["text"])
        self.assertIn("fourteen days", self.idx["LSV-9"]["text"])
        self.assertIn("within one month", self.idx["LSV-11"]["text"])
        self.assertIn("in this reprint", self.idx["LSV-12"]["text"].lower())
        self.assertIn("liable for any damage", self.idx["LSV-5"]["text"])

    def test_no_claim_about_fences_in_the_facts(self):
        for k, v in self.idx.items():
            if k.startswith("LSV-"):
                self.assertIsNone(re.search(r"bfences?b", v["text"].lower()), k)

    def test_rule_reaches_the_prompt_and_is_filtered_by_its_prefix(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        import factpick  # noqa: E402
        p = app.system_prompt("en", TODAY)
        self.assertIn("10-surveyors.", p)
        self.assertIn("Land Surveyors entries", p)
        self.assertNotIn("10-surveyors.", factpick.filter_rules(app.TOPIC_RULES, {"EMP"}, app.KNOWN_PREFIXES))
        self.assertIn("10-surveyors.", factpick.filter_rules(app.TOPIC_RULES, {"LSV"}, app.KNOWN_PREFIXES))


if __name__ == "__main__":
    unittest.main()

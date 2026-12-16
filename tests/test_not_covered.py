"""A correct "not covered" answer is kept even when the model puts that only in the triage and leaves rights empty."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

PLAN = [{"step": "Get legal advice", "detail": "Contact Legal Aid (Jabatan Bantuan Guaman)."}]


class TestNotCovered(unittest.TestCase):
    def setUp(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        self.app = app

    def test_empty_rights_with_triage_becomes_one_uncited_right(self):
        out = self.app.clean({"area": "other", "issue_type": "other", "rights": [], "action_plan": PLAN,
                              "triage": "The verified facts do not cover public universities."})
        self.assertEqual(len(out["rights"]), 1)
        self.assertEqual(out["rights"][0]["fact_ids"], [])
        self.assertTrue(out["low_confidence"])
        self.assertEqual(out["sources"], [])
        self.assertIn("public universities", out["rights_30s"])

    def test_an_answer_packed_into_rights_is_read_back(self):
        rest = '[{"text": "A right", "fact_ids": []}], "triage": "T", "action_plan": [{"step": "S", "detail": "D"}]'
        for packed in (rest + "}", rest, rest.replace('"triage": ', '"triage">') + "}]"):
            out = self.app.clean({"area": "gig", "rights": packed})
            self.assertEqual((out["triage"], out["rights"][0]["text"], out["action_plan"][0]["step"]), ("T", "A right", "S"))
        with self.assertRaises(ValueError):
            self.app.clean({"area": "gig", "rights": "[broken"})

    def test_empty_rights_and_empty_triage_is_still_rejected(self):
        with self.assertRaises(ValueError):
            self.app.clean({"area": "other", "issue_type": "other", "rights": [], "action_plan": PLAN, "triage": ""})

    def test_cited_rights_are_unchanged(self):
        fid = next(iter(self.app.FACT_INDEX))
        out = self.app.clean({"area": "other", "issue_type": "other", "triage": "Some triage.", "action_plan": PLAN,
                              "rights": [{"text": "A right.", "fact_ids": [fid]}]})
        self.assertEqual([r["fact_ids"] for r in out["rights"]], [[fid]])
        self.assertFalse(out["low_confidence"])


if __name__ == "__main__":
    unittest.main()

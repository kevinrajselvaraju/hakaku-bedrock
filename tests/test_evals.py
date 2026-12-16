"""The eval cases must stay valid, and the scorer must catch what it claims to catch. No Bedrock calls."""
import datetime as dt
import os
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "evals"))
import run  # noqa: E402

TODAY = dt.date(2026, 12, 5)


class TestEvals(unittest.TestCase):
    def test_cases_are_valid_and_cover_what_was_asked(self):
        cases = run.load_cases()
        self.assertEqual(run.validate(cases), [])
        self.assertGreaterEqual(len(cases), 60)
        tags = [t for c in cases for t in c.get("tags", [])]
        for tag, least in (("injection", 3), ("off-topic", 3), ("sabah", 1), ("sarawak", 1), ("notice", 1),
                           ("passed", 1), ("two-issues", 1), ("slang", 1), ("no-date", 1)):
            self.assertGreaterEqual(tags.count(tag), least, tag)
        self.assertEqual({c["language"] for c in cases}, {"en", "ms", "zh", "ta"})

    def test_scorer_passes_a_good_answer_and_names_each_failure(self):
        case = {"issue_type": ["unfair_dismissal"], "exact_date": "today-1", "last_day": "event+60d",
                "deadline_status": "open", "must_not_include": ["you will win"]}
        good = {"issue_type": "unfair_dismissal", "sources": [{"id": "X-1"}], "triage": "See s.20.",
                "deadline": {"status": "open", "last_day": "2027-02-02"}}
        self.assertEqual(run.score(case, 200, good, TODAY, "IR Act s.20"), [])
        bad = dict(good, issue_type="other", sources=[], triage="You will win under s.777. Call 03-1234 5678.")
        reasons = " / ".join(run.score(case, 200, bad, TODAY, "IR Act s.20"))
        for part in ("issue_type", "contains", "no citation", "777", "phone number"):
            self.assertIn(part, reasons)
        self.assertEqual(run.score(case, 502, {"error": "model_unavailable"}, TODAY, ""),
                         ["HTTP 502 model_unavailable"])

    def test_summary_numbers(self):
        rows = [{"reasons": [], "ms": 100, "cited": True, "wants_citation": True},
                {"reasons": ["x"], "ms": 300, "cited": False, "wants_citation": True}]
        totals = run.summary(rows, "m", "2026-12-05")
        self.assertEqual((totals["pass_rate"], totals["citation_rate"], totals["avg_latency_ms"]), (0.5, 0.5, 200))

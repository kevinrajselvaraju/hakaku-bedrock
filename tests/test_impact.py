"""Anonymous counters: the event validator, the analysed log line and the daily stats file."""
import contextlib
import datetime
import io
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

try:
    import app
    import stats
except ImportError:
    app = None

GOOD = {"action": "letter_pdf", "area": "work"}


def post(body):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        r = app.handler({"httpMethod": "POST", "path": "/event", "body": json.dumps(body)})
    return r["statusCode"], out.getvalue()


@unittest.skipIf(app is None, "boto3 not installed")
class TestEvent(unittest.TestCase):
    def test_allowed_event_logs_only_action_and_area(self):
        code, log = post(GOOD)
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(log), {"event": "action", "action": "letter_pdf", "area": "work"})

    def test_rejects_unknown_keys_long_strings_and_other_values(self):
        for body in (dict(GOOD, text="hello"), dict(GOOD, area="x" * 33), dict(GOOD, action="x" * 33),
                     dict(GOOD, action="delete"), dict(GOOD, area="my boss is Ali"), dict(GOOD, area=["work"]),
                     {"action": "letter_pdf"}, {}):
            code, log = post(body)
            self.assertEqual((code, log), (400, ""), body)

    def test_analysed_log_line_holds_no_user_text(self):
        today = datetime.date(2026, 12, 6)
        ctx = {"lang": "en", "area": "work", "today": today, "exact": datetime.date(2026, 11, 20), "notice_end_date": "",
               "simple_mode": True, "has_attachment": False}
        data = app.clean({"area": "work", "issue_type": "unfair_dismissal",
                          "triage": "SECRET-TEXT", "letter": "SECRET-TEXT",
                          "rights": [{"text": "SECRET-TEXT"}], "action_plan": [{"step": "SECRET-TEXT", "detail": "x"}]})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            app.finish(ctx, data, {"inputTokens": 1, "outputTokens": 2}, "model", 0)
        line = json.loads(out.getvalue())
        self.assertNotIn("SECRET", out.getvalue())
        self.assertEqual((line["deadline_kind"], line["deadline_status"]), ("date", "open"))
        self.assertEqual((line["language"], line["simple_mode"], line["has_attachment"]), ("en", True, False))


@unittest.skipIf(app is None, "boto3 not installed")
class TestStats(unittest.TestCase):
    def test_build(self):
        found = {"by_day": {"2026-12-06 00:00:00.000": 3}, "by_area": {"work": 2, "scam": 1},
                 "by_language": {"en": 3}, "dated": {"open": 1, "passed": 1}, "actions": {"letter_pdf": 1},
                 "feedback": {"1": 3, "0": 1}}
        d = stats.build(found, datetime.date(2026, 12, 6))
        self.assertEqual((d["from"], d["to"], len(d["by_day"])), ("2026-11-30", "2026-12-06", 7))
        self.assertEqual((d["total"], d["by_day"][-1]["n"], d["helpful_rate"]), (3, 3, 0.75))
        self.assertEqual(d["deadlines"], {"found": 2, "passed": 1, "live": 1})

    def test_no_feedback_gives_no_rate(self):
        empty = {name: {} for name in stats.QUERIES}
        self.assertIsNone(stats.build(empty, datetime.date(2026, 12, 6))["helpful_rate"])

    def test_query_results_become_counts(self):
        class Logs:
            def start_query(self, **kw):
                return {"queryId": "q"}

            def get_query_results(self, queryId):
                return {"status": "Complete",
                        "results": [[{"field": "key", "value": "work"}, {"field": "n", "value": "4"}]]}

        self.assertEqual(stats.counts(Logs(), ["g"], "q", 0, 1), {"work": 4})

    def test_deploy_keeps_the_published_file(self):
        with open(os.path.join(ROOT, "deploy.ps1"), encoding="utf-8") as f:
            self.assertIn('--exclude "stats.json"', f.read())


if __name__ == "__main__":
    unittest.main()

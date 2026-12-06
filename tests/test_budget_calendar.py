"""Daily call cap (protects the lease budget) and the calendar reminders."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))


class FakeCW:
    def __init__(self, sums):
        self.sums, self.calls = sums, 0

    def get_metric_statistics(self, **kw):
        self.calls += 1
        assert kw["Namespace"] == "AWS/Lambda" and kw["MetricName"] == "Invocations"
        return {"Datapoints": [{"Sum": x} for x in self.sums]}


class TestQuota(unittest.TestCase):
    def setUp(self):
        try:
            import quota
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        self.q = quota
        quota._cache.update(at=0.0, n=0)

    def test_off_when_limit_is_zero(self):
        self.assertFalse(self.q.over_limit(limit=0, client=FakeCW([9999])))

    def test_over_and_under(self):
        self.assertTrue(self.q.over_limit(limit=100, name="f", clock=lambda: 1000.0, client=FakeCW([60, 40])))
        self.q._cache.update(at=0.0, n=0)
        self.assertFalse(self.q.over_limit(limit=100, name="f", clock=lambda: 1000.0, client=FakeCW([60, 39])))

    def test_count_is_cached_for_two_minutes(self):
        cw = FakeCW([1])
        self.q.over_limit(limit=100, name="f", clock=lambda: 1000.0, client=cw)
        self.q.over_limit(limit=100, name="f", clock=lambda: 1060.0, client=cw)
        self.assertEqual(cw.calls, 1)
        self.q.over_limit(limit=100, name="f", clock=lambda: 1200.0, client=cw)
        self.assertEqual(cw.calls, 2)

    def test_fails_open(self):
        class Broken:
            def get_metric_statistics(self, **kw):
                raise RuntimeError("no access")
        self.assertFalse(self.q.over_limit(limit=1, name="f", clock=lambda: 1.0, client=Broken()))

    def test_handler_refuses_model_work_but_not_health_or_feedback(self):
        import app
        orig = app.quota.over_limit
        app.quota.over_limit = lambda *a, **k: True
        try:
            r = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps({"situation": "x" * 40})})
            self.assertEqual(r["statusCode"], 503)
            self.assertEqual(json.loads(r["body"])["error"], "daily_limit")
            self.assertEqual(app.handler({"httpMethod": "GET", "path": "/health"})["statusCode"], 200)
            fb = app.handler({"httpMethod": "POST", "path": "/feedback", "body": json.dumps({"helpful": True, "area": "other"})})
            self.assertEqual(fb["statusCode"], 200)
        finally:
            app.quota.over_limit = orig

    def test_template_wires_the_cap(self):
        t = open(os.path.join(ROOT, "infra", "template.yaml"), encoding="utf-8").read()
        self.assertIn("DailyCallLimit", t)
        self.assertIn("DAILY_CALL_LIMIT: !Ref DailyCallLimit", t)
        self.assertIn("cloudwatch:GetMetricStatistics", t)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestCalendarReminders(unittest.TestCase):
    def alarms(self, days_left):
        html = open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8").read()
        m = re.search(r"function icsText.*?\n(?=\n// ----)", html, re.S)
        self.assertTrue(m)
        script = (
            "var el={};function $(i){return el[i]||(el[i]={})}\n" + m.group(0) +
            "\ncalendar({kind:'date',status:'open',last_day:'2027-03-01',rule:'Test rule',days_left:%d});"
            "console.log(decodeURIComponent($('icsLink').href.split(',')[1]));" % days_left)
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=30, check=True).stdout
        return re.findall(r"TRIGGER:(\S+)", out)

    def test_long_deadline_gets_four_reminders(self):
        self.assertEqual(self.alarms(60), ["-P30D", "-P14D", "-P7D", "-P1D"])

    def test_short_deadline_skips_reminders_already_past(self):
        self.assertEqual(self.alarms(10), ["-P7D", "-P1D"])

    def test_last_day_still_gets_a_reminder(self):
        self.assertEqual(self.alarms(0), ["-P1D"])


if __name__ == "__main__":
    unittest.main()

"""Regressions from the December 2026 security and architecture review."""
import datetime
import json
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

import deadlines  # noqa: E402
import mask  # noqa: E402
import scrub  # noqa: E402

try:
    import app
    import stream_app
except ImportError:  # boto3 missing
    app = stream_app = None


class TestPlainCode(unittest.TestCase):
    def test_masking_long_input_stays_fast(self):
        t0 = time.time()
        for text in ("a" * 200000, "a." * 100000, "acc" + " " * 200000, "a@" * 100000):
            mask.mask(text)
        self.assertLess(time.time() - t0, 10)

    def test_invented_links_and_numbers_are_removed(self):
        clean = scrub.Scrubber("See https://www.bnm.gov.my/complaints and call 999.")
        for bad in ("bit.ly/x1", "claim.xyz/pay", "refund-bnm.my", "evil.example/login", "gov.my/other",
                    "https://bnm.gov.my/comp", "+44 20 7946 0958", "012.345.6789"):
            self.assertNotIn(bad, clean(f"Go to {bad} now."), bad)
        for good in ("https://www.bnm.gov.my/complaints", "bnm.gov.my", "999", "e.g. RM1,000.50 under s.20"):
            self.assertIn(good, clean(f"Go to {good} now."), good)

    def test_dates_on_29_february(self):
        leap = datetime.date(2028, 2, 29)
        self.assertEqual(deadlines.parse_date("2028-02-01", leap), datetime.date(2028, 2, 1))
        self.assertEqual(deadlines.parse_notice_end("2028-03-01", leap), datetime.date(2028, 3, 1))

    def test_deployment_permissions_and_limits(self):
        with open(os.path.join(ROOT, "infra", "template.yaml"), encoding="utf-8") as f:
            t = f.read()
        stream = t[t.index("  StreamFunction:"):t.index("  StreamLogGroup:")]
        self.assertIn("- bedrock:InvokeModel\n", stream)
        stats = t[t.index("  StatsFunction:"):t.index("  StatsLogGroup:")]
        self.assertIn("!Ref TelegramLogGroup", stats)
        self.assertIn("!GetAtt TelegramLogGroup.Arn", stats)
        self.assertIn("149.154.160.0/20", t)


@unittest.skipIf(app is None, "boto3 not installed")
class TestRequests(unittest.TestCase):
    def test_followup_masks_before_cutting(self):
        seen = []

        def fake(model_id, system, content, *args):
            seen.append(content[0]["text"])
            raise RuntimeError("stop")

        with mock.patch.object(app, "converse_tool", fake), mock.patch.object(app, "pick_files", return_value=[]), \
                mock.patch("builtins.print"):
            app.followup({"question": "x" * 492 + " 900101-01-1234",
                          "previous_answer_summary": "y" * 1492 + " 900101-01-1234"})
        self.assertTrue(seen)
        self.assertNotIn("900101", seen[0])

    def test_wrong_types_do_not_crash(self):
        with mock.patch.object(app, "pick_files", return_value=["tenancy"]), \
                mock.patch.object(app, "analyse", side_effect=RuntimeError("stop")), mock.patch("builtins.print"):
            for path, body in (("/analyze", {"situation": "My landlord kept my deposit", "language": [],
                                             "area": {}, "when": []}),
                               ("/followup", {"question": "What now then?", "language": {}}),
                               ("/feedback", {"helpful": True, "area": []})):
                out = app.handler({"httpMethod": "POST", "path": path, "body": json.dumps(body)})
                self.assertIn(out["statusCode"], (200, 502), path)

    def test_no_second_model_call_once_time_is_short(self):
        calls = []

        def fail(*args):
            calls.append(args)
            raise TimeoutError

        with mock.patch.object(app, "call_model", fail), mock.patch("builtins.print"):
            with self.assertRaises(RuntimeError):
                app.analyse("s", "u", time.monotonic() - 1)
            self.assertEqual(len(calls), 1)
            with self.assertRaises(RuntimeError):
                app.analyse("s", "u", time.monotonic() + 60)
            self.assertEqual(len(calls), 5)

    def test_stream_holds_back_half_sentences_and_scrubs(self):
        half = '{"rights": [{"text": "Call 012-345 6789 or see claim.xyz/pay", "fact_ids": []}, {"text": "See bit.l'
        shown = stream_app.partial_rights(half)
        self.assertNotIn("6789", shown)
        self.assertNotIn("claim.xyz", shown)
        self.assertNotIn("See", shown.split(scrub.BLANK)[-1])

    def test_verified_sources_survive_the_scrubber(self):
        for fact_id, fact in app.FACT_INDEX.items():
            self.assertEqual(app.SCRUB(fact["text"]), fact["text"], fact_id)

    def test_a_passing_mention_does_not_pull_in_a_rule(self):
        prompt = app.system_prompt("en", datetime.date(2026, 12, 6), ["legal_aid", "epf_socso"])
        for absent in ("\n10as. ", "\n10bf. ", "\n10by. "):
            self.assertNotIn(absent, prompt)
        relief = app.system_prompt("en", datetime.date(2026, 12, 6), ["legal_aid", "specific_relief"])
        self.assertNotIn("\n10co. ", relief)  # SPR there means the Election Commission
        self.assertNotIn("\n10cw. ", app.system_prompt("en", datetime.date(2026, 12, 6), ["legal_aid", "neighbours"]))
        self.assertNotIn("\n10cz. ", app.system_prompt("en", datetime.date(2026, 12, 6), ["legal_aid", "tenancy"]))


class TestTooLong(unittest.TestCase):
    def test_over_long_text_is_refused_not_cut(self):
        _, error = app.prepare({"situation": "I was fired. " * 200, "language": "en"})
        self.assertEqual((error["statusCode"], "too_long" in error["body"]), (400, True))


if __name__ == "__main__":
    unittest.main()

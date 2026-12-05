"""Regressions from the December 2026 security and architecture review."""
import json
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

import mask  # noqa: E402

try:
    import app
except ImportError:  # boto3 missing
    app = None


class TestPlainCode(unittest.TestCase):
    def test_masking_long_input_stays_fast(self):
        t0 = time.time()
        for text in ("a" * 200000, "a." * 100000, "acc" + " " * 200000, "a@" * 100000):
            mask.mask(text)
        self.assertLess(time.time() - t0, 10)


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
            self.assertEqual(len(calls), 4)


if __name__ == "__main__":
    unittest.main()

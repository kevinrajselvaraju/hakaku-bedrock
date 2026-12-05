"""Staging and production stay separate, and the smoke test catches broken answers."""
import contextlib
import io
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tests"))

import smoke  # noqa: E402

GOOD = dict.fromkeys(smoke.SHAPE, "x")
GOOD.update(today="2026-12-06", deadline={"kind": "date", "status": "open", "headline": "h", "rule": "r",
                                          "last_day": "2027-01-15", "days_left": 40})


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


def run(replies):
    def call(url, body=None):
        return {"ok": True} if url.endswith("/health") else replies

    with contextlib.redirect_stdout(io.StringIO()):
        return smoke.main("https://example.test/prod/", call=call, wait=lambda s: None)


class TestSmoke(unittest.TestCase):
    def test_good_answers_pass(self):
        self.assertEqual(run(GOOD), 0)

    def test_broken_answers_fail(self):
        for bad in ({}, dict(GOOD, rights=[]), dict(GOOD, deadline={}),
                    dict(GOOD, deadline=dict(GOOD["deadline"], days_left=3)),
                    dict(GOOD, deadline=dict(GOOD["deadline"], kind="none"))):
            self.assertEqual(run(bad), 1, bad)

    def test_unreachable_api_fails(self):
        def call(url, body=None):
            raise OSError("down")

        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(smoke.main("https://example.test", call=call, wait=lambda s: None), 1)

    def test_expects_the_same_keys_as_the_demo_files(self):
        import test_demo

        self.assertEqual(smoke.SHAPE, test_demo.SHAPE)


class TestScripts(unittest.TestCase):
    def test_both_scripts_use_the_same_stacks_and_run_the_smoke_test(self):
        for name in ("deploy.ps1", "deploy.sh"):
            script = read(name)
            for wanted in ("hakaku-staging", "smoke.py", 'stats.json', "AllowedOrigin", "EnableGuardrail"):
                self.assertIn(wanted, script, name)

    def test_stacks_do_not_share_telegram_parameters(self):
        self.assertNotIn("/hakaku/telegram", read(os.path.join("infra", "template.yaml")))


if __name__ == "__main__":
    unittest.main()

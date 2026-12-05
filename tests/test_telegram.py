"""Telegram webhook: secret check, commands, reply content, and nothing private in logs."""
import contextlib
import io
import json
import os
import sys
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

try:
    import telegram
except ImportError:
    telegram = None

SITE = "https://example.cloudfront.net"
ANSWER = {"area": "work", "issue_type": "unfair_dismissal", "rights": [{"text": "r"}], "triage": "t",
          "action_plan": [{"step": "Step%d" % i, "detail": "d"} for i in range(1, 6)],
          "agency": {"name": "JPPM", "how": "File in person"}, "letter": "l", "event_date": ""}
WORK = "I was fired and my employer has not paid my last salary."


def call(text, secret="right", chat_type="private", message=None):
    sent = []
    message = message or {"chat": {"id": 987654321, "type": chat_type}, "text": text}
    event = {"headers": {"X-Telegram-Bot-Api-Secret-Token": secret}, "body": json.dumps({"message": message})}
    out = io.StringIO()
    with mock.patch.object(telegram, "secret", return_value="right"), \
            mock.patch.object(telegram, "send", lambda chat, reply: sent.append(reply)), \
            mock.patch.object(telegram.app, "pick_files", return_value=["employment_peninsular"]), \
            mock.patch.object(telegram.app, "call_model", return_value=(ANSWER, {})), \
            mock.patch.dict(os.environ, {"SITE_URL": SITE}), contextlib.redirect_stdout(out):
        code = telegram.handler(event)["statusCode"]
    return code, sent, out.getvalue()


@unittest.skipIf(telegram is None, "boto3 not installed")
class TestTelegram(unittest.TestCase):
    def test_wrong_or_missing_secret_is_rejected(self):
        for given in ("wrong", ""):
            self.assertEqual(call(WORK, secret=given)[:2], (403, []))

    def test_work_example_gets_deadline_three_actions_agency_and_link(self):
        code, sent, log = call(WORK)
        self.assertEqual(code, 200)
        reply = sent[0]
        for wanted in ("DEADLINE\n", "3. Step3", "JPPM", SITE, "not legal advice"):
            self.assertIn(wanted, reply)
        self.assertNotIn("Step4", reply)
        self.assertNotIn("fired", log)
        self.assertNotIn("987654321", log)

    def test_language_command(self):
        self.assertEqual(telegram.parse("/bm Saya dipecat"), ("", "ms", "Saya dipecat"))
        self.assertEqual(telegram.parse("/en\nI was fired"), ("", "en", "I was fired"))
        self.assertEqual(telegram.parse("/help@HakAkuBot"), ("/help", "en", ""))
        self.assertIn("TARIKH AKHIR", call("/bm " + WORK)[1][0])

    def test_start_and_help_in_both_languages_with_disclaimer(self):
        for command in ("/start", "/help"):
            reply = call(command)[1][0]
            self.assertIn("not legal advice", reply)
            self.assertIn("bukan nasihat guaman", reply)
        self.assertNotIn("not legal advice", call("/bm /help")[1][0])

    def test_groups_are_ignored_and_photos_get_a_hint(self):
        self.assertEqual(call(WORK, chat_type="group")[:2], (200, []))
        self.assertIn("as text", call("", message={"chat": {"id": 1, "type": "private"}, "photo": []})[1][0])

    def test_slow_analysis_gives_a_busy_reply(self):
        with mock.patch.object(telegram, "BUDGET_SECONDS", 0.05), \
                mock.patch.object(telegram, "analyse_message", lambda *a: time.sleep(0.3)):
            self.assertEqual(call(WORK)[1], [telegram.app.BUSY["en"]])

    def test_long_reply_keeps_the_link_and_disclaimer(self):
        data = {"deadline": {"headline": "h" * 9000}, "action_plan": [], "agency": {}}
        with mock.patch.dict(os.environ, {"SITE_URL": SITE}):
            reply = telegram.format_reply(data, "en")
        self.assertLessEqual(len(reply), telegram.MAX_REPLY)
        self.assertTrue(reply.endswith(telegram.app.DISCLAIMER["en"]))
        self.assertIn(SITE, reply)


if __name__ == "__main__":
    unittest.main()

"""PDPA basics: consent before anything is sent, and a notice that says who runs the app and how to reach them."""
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
try:
    import app
    import telegram
except ImportError:  # boto3 missing
    app = telegram = None


def read(name):
    with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
        return f.read()


class TestPages(unittest.TestCase):
    def test_every_way_of_sending_asks_for_consent_first(self):
        page = read("index.html")
        self.assertIn('<input type="checkbox" id="agree">', page)
        self.assertNotIn('id="agree" checked', page)
        for guard in ("$('attach').onclick=function(){if(agreed())", "if(!file||!agreed())return",
                      "if(q.length<5||!agreed())return", " if(!agreed())return;"):
            self.assertIn(guard, page)
        for key in ("agree", "readNotice", "needAgree"):
            self.assertEqual(page.count("{" + key + ":'") + page.count("," + key + ":'"), 4, key)

    def test_the_notice_names_the_team_and_a_contact_in_both_languages(self):
        page = read("privacy.html")
        self.assertNotRegex(page, r"\[CONTACT EMAIL\]|\[E-MEL HUBUNGAN\]")
        self.assertGreaterEqual(page.count("Team Spark Surge from UTHM"), 4)
        self.assertGreaterEqual(page.count("a@sample.com"), 4)


@unittest.skipIf(app is None, "boto3 not installed")
class TestBackend(unittest.TestCase):
    def test_telegram_start_gives_the_notice(self):
        with mock.patch.dict(os.environ, {"SITE_URL": "https://site.example"}):
            reply = telegram.reply_for({"text": "/start"})
        for wanted in ("By sending a message you agree", "https://site.example/privacy.html",
                       "privacy.html#ms", "a@sample.com"):
            self.assertIn(wanted, reply)

    def test_the_log_records_consent_only_as_yes_or_no(self):
        with mock.patch.object(app, "converse_tool", return_value=({}, {})), mock.patch("builtins.print") as out:
            app.handler({"httpMethod": "POST", "path": "/extract", "body": json.dumps({
                "consent": True, "attachment": {"media_type": "image/jpeg", "data": "/9j/eA=="}})})
        self.assertIn('"consent": true', str(out.call_args_list))


if __name__ == "__main__":
    unittest.main()

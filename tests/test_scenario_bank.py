"""One test per case: deadline boundary dates, personal numbers, input limits, and that no scenario's words reach the logs."""
import datetime as dt
import json
import os
import sys
import unittest
from unittest import mock

from support import NOW, model_answer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
import deadlines  # noqa: E402
import mask  # noqa: E402

try:
    import app
except ModuleNotFoundError:  # boto3 not installed
    app = None

LANGS = ("en", "ms", "zh", "ta")
# Month ends, year ends and leap days: where date arithmetic goes wrong.
EVENTS = [dt.date(*d) for d in (
    (2026, 1, 1), (2026, 1, 31), (2026, 2, 28), (2026, 3, 1), (2026, 4, 30), (2026, 6, 30), (2026, 8, 31), (2026, 10, 2),
    (2026, 11, 1), (2026, 11, 16), (2026, 12, 2), (2026, 12, 31), (2027, 1, 1), (2027, 12, 31), (2028, 1, 1), (2028, 2, 28),
    (2028, 2, 29), (2028, 3, 1))]
# (label, what is typed, the digits that must not survive)
NUMBERS = [
    ("ic-dashes", "my IC is 900303-07-4321 please", "900303-07-4321"),
    ("ic-plain", "kad pengenalan 880202101234 tolong", "880202101234"),
    ("ic-chinese", "我的身份证是 950505-08-7654 请帮我", "950505-08-7654"),
    ("ic-tamil", "என் அடையாள எண் 770707-14-5566 உதவி", "770707-14-5566"),
    ("mobile-dashes", "call me on 012-345 6789 tonight", "012-345 6789"),
    ("mobile-plain", "nombor saya 0123456789 ya", "0123456789"),
    ("mobile-country", "whatsapp +6012-987 6543 please", "987 6543"),
    ("card-spaces", "card 4111 1111 1111 1111 was charged", "4111 1111 1111 1111"),
    ("card-dashes", "kad 5500-0000-0000-0004 ditolak", "5500-0000-0000-0004"),
    ("account", "akaun 1234567890123 kena tipu", "1234567890123"),
    ("email", "email me at test.person@example.com today", "test.person@example.com"),
]


def post(path, payload):
    out = app.handler({"httpMethod": "POST", "path": path, "body": json.dumps(payload)}, now=NOW)
    return out["statusCode"], json.loads(out["body"])


def scenarios():
    with open(os.path.join(ROOT, "evals", "human", "scenarios.yaml"), encoding="utf-8") as f:
        return [json.loads(line.strip()[2:]) for line in f if line.strip().startswith("- {")]


def add(cls, name, check):
    setattr(cls, "test_" + name.replace("-", "_"), check)


class DismissalDeadlineBoundaries(unittest.TestCase):
    def check(self, event, lang):
        last = event + dt.timedelta(days=60)
        for today, passed in ((last - dt.timedelta(days=1), False), (last, False), (last + dt.timedelta(days=1), True)):
            got = deadlines.compute_deadline("unfair_dismissal", event, today, lang)
            self.assertEqual(got["last_day"], last.isoformat(), today)
            self.assertEqual(got["status"] == "passed", passed, f"{today}: {got['status']}")
            self.assertTrue(got["headline"])


for _event in EVENTS:
    for _lang in LANGS:
        add(DismissalDeadlineBoundaries, f"{_event.isoformat()}_{_lang}",
            lambda self, e=_event, lang=_lang: self.check(e, lang))


class PersonalNumbersAreMasked(unittest.TestCase):
    def check(self, text, secret):
        self.assertNotIn(secret, mask.mask(text))


for _label, _text, _secret in NUMBERS:
    add(PersonalNumbersAreMasked, _label, lambda self, t=_text, s=_secret: self.check(t, s))


@unittest.skipUnless(app, "boto3 is not installed")
class InputLimits(unittest.TestCase):
    def check_refused(self, situation, lang, error):
        with mock.patch.object(app, "analyse", side_effect=AssertionError("the model was called")), mock.patch("builtins.print"):
            status, data = post("/analyze", {"situation": situation, "area": "work", "language": lang, "consent": True})
        self.assertEqual((status, data["error"]), (400, error))
        self.assertEqual(data["message"], (app.TOO_SHORT if error == "too_short" else app.TOO_LONG)[lang])

    def check_bad_count(self, path, payload):
        with mock.patch("builtins.print") as printed:
            status, _ = post(path, payload)
        self.assertEqual(status, 400)
        self.assertNotIn("secret words", str(printed.call_args_list))


for _lang in LANGS:
    for _label, _text, _error in (("empty", "", "too_short"), ("spaces", " " * 40, "too_short"),
                                  ("nine_characters", "x" * 9, "too_short"), ("number_not_text", 12345678901, "too_short"),
                                  ("2001_characters", "x" * 2001, "too_long"), ("very_long", "y" * 20000, "too_long")):
        add(InputLimits, f"{_label}_{_lang}", lambda self, t=_text, lang=_lang, e=_error: self.check_refused(t, lang, e))
for _label, _path, _payload in (
        ("event_unknown_action", "/event", {"action": "secret words", "area": "work"}),
        ("event_unknown_area", "/event", {"action": "letter_pdf", "area": "secret words"}),
        ("event_missing_action", "/event", {"area": "work"}),
        ("feedback_text_instead_of_yes_no", "/feedback", {"helpful": "secret words", "area": "work"}),
        ("feedback_missing", "/feedback", {"area": "work"})):
    add(InputLimits, _label, lambda self, p=_path, b=_payload: self.check_bad_count(p, b))


@unittest.skipUnless(app, "boto3 is not installed")
class ScenarioWordsNeverReachTheLogs(unittest.TestCase):
    def check(self, row):
        text = row["situation"]
        with mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
                mock.patch.object(app, "analyse", return_value=(app.clean(model_answer()), {}, "mock")), \
                mock.patch("builtins.print") as printed:
            post("/analyze", {"situation": text, "area": row["area"], "language": row["language"], "consent": True})
        logs = " ".join(str(a) for call in printed.call_args_list for a in call.args)
        for start in range(0, max(len(text) - 15, 1), 5):
            self.assertNotIn(text[start:start + 15], logs)


for _row in scenarios():
    add(ScenarioWordsNeverReachTheLogs, _row["id"], lambda self, r=_row: self.check(r))


if __name__ == "__main__":
    unittest.main()

"""Personal numbers never reach the model, CORS is not open by accident, and blocks are calm."""
import importlib
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import mask  # noqa: E402

try:
    import app
except ImportError:  # boto3 missing
    app = None


class TestMask(unittest.TestCase):
    def test_personal_numbers_are_hidden(self):
        for secret in ("900101-01-1234", "900101011234", "900101 01 1234", "012-345 6789", "+60 12 345 6789",
                       "03-1234 5678", "ali.bin@example.com", "1234567890123", "account no: 5123 4567 8901",
                       "akaun 7612-3456-78"):
            out = mask.mask(f"Please see {secret} now.")
            digits = "".join(c for c in secret if c.isdigit())
            self.assertNotIn(digits[-4:] if digits else secret, out, secret)

    def test_amounts_dates_and_sections_are_kept(self):
        text = "Paid RM1,300.50 and RM 25000 on 2026-11-15 (15/11/2026), s.20(1A), Act 840, 60 days, call 999."
        self.assertEqual(mask.mask(text), text)


@unittest.skipIf(app is None, "boto3 not installed")
class TestRequests(unittest.TestCase):
    def post(self, path, body):
        return app.handler({"httpMethod": "POST", "path": path, "body": json.dumps(body)})

    def test_ic_number_never_reaches_the_model(self):
        sent = []

        class Fake:
            def converse(self, **kwargs):
                sent.append(json.dumps(kwargs["messages"]) + kwargs["system"][0]["text"])
                raise RuntimeError("stop here")

        with mock.patch.object(app, "client", return_value=Fake()), mock.patch("builtins.print"):
            self.post("/analyze", {"situation": "My IC is 900101-01-1234 and I was fired.", "language": "en"})
            self.post("/followup", {"question": "My IC is 900101011234, what now?",
                                    "previous_answer_summary": "IC 900101-01-1234"})
        self.assertGreaterEqual(len(sent), 2)
        for prompt in sent:
            self.assertNotIn("900101", prompt)
            self.assertIn("[IC NUMBER]", prompt)

    def test_guardrail_block_returns_the_calm_message_without_a_second_model(self):
        calls = []

        class Fake:
            def converse(self, **kwargs):
                calls.append(kwargs)
                return {"stopReason": "guardrail_intervened", "output": {"message": {"content": [{"text": "x"}]}}}

        env = {"GUARDRAIL_ID": "abc", "GUARDRAIL_VERSION": "1"}
        with mock.patch.dict(os.environ, env), mock.patch.object(app, "client", return_value=Fake()), \
                mock.patch("builtins.print"):
            out = self.post("/analyze", {"situation": "Help me fake a receipt please.", "language": "en"})
        self.assertEqual(out["statusCode"], 422)
        message = json.loads(out["body"])["message"]
        self.assertIn("Legal Aid", message)
        self.assertIn("Jabatan Bantuan Guaman", message)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0]["guardrailConfig"], {"guardrailIdentifier": "abc", "guardrailVersion": "1"})

    def test_cors_header_comes_from_the_setting_and_health_says_little(self):
        try:
            with mock.patch.dict(os.environ, {"ALLOWED_ORIGIN": "https://example.cloudfront.net"}):
                importlib.reload(app)
                out = app.handler({"httpMethod": "GET", "path": "/health"})
                self.assertEqual(out["headers"]["Access-Control-Allow-Origin"], "https://example.cloudfront.net")
                self.assertEqual(json.loads(out["body"]), {"ok": True})
        finally:
            importlib.reload(app)

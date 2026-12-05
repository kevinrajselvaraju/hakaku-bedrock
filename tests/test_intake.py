import base64
import datetime as dt
import json
import os
import sys
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
import intake as I  # noqa: E402

try:
    import app
except ModuleNotFoundError:  # boto3 not installed
    app = None

TODAY = dt.date(2026, 12, 5)
JPEG = base64.b64encode(b"\xff\xd8\xff\xe0SECRETBYTES").decode()


def tool(name, data):
    client = mock.Mock()
    client.converse.return_value = {"output": {"message": {"content": [{"toolUse": {"name": name, "input": data}}]}}}
    return client


def post(path, body):
    r = app.handler({"httpMethod": "POST", "path": path, "body": json.dumps(body)})
    return r["statusCode"], json.loads(r["body"])


class TestNeeds(unittest.TestCase):
    def keys(self, area, text, exact=None):
        return [q["key"] for q in I.needs(area, text, exact, "en")]

    def test_missing_facts(self):
        self.assertEqual(self.keys("work", "I was fired"), ["location", "event_date"])
        self.assertEqual(self.keys("work", "I was fired in Sabah", TODAY), [])
        self.assertEqual(self.keys("work", "[Location: Sarawak] my pay is late"), [])
        self.assertEqual(self.keys("consumer", "The phone broke"), ["amount_rm"])
        self.assertEqual(self.keys("consumer", "I paid RM1,200"), [])
        self.assertEqual(self.keys("renting", "My landlord kept my deposit"), [])

    def test_questions_in_every_language(self):
        for lang in ("en", "ms", "zh", "ta"):
            q = I.needs("work", "x", None, lang)[0]
            self.assertTrue(q["question"])
            self.assertEqual([o["value"] for o in q["options"]], ["Peninsular", "Sabah", "Sarawak"])


class TestChecklists(unittest.TestCase):
    def test_every_issue_has_items_in_every_language(self):
        for issue, items in I.CHECKLISTS.items():
            for item in items:
                self.assertEqual(set(item), {"en", "ms", "zh", "ta"}, issue)
        if app:
            self.assertEqual(set(I.CHECKLISTS), app.ISSUES)


class TestAttachmentChecks(unittest.TestCase):
    def test_accepts_jpeg_and_pdf_only(self):
        self.assertIn("image", I.content_block({"media_type": "image/jpeg", "data": JPEG}))
        pdf = base64.b64encode(b"%PDF-1.4 x").decode()
        self.assertEqual(I.content_block({"media_type": "application/pdf", "data": pdf})["document"]["name"], "attachment")
        big = base64.b64encode(b"%PDF-" + b"0" * (2 * 1024 * 1024)).decode()
        for bad in (None, {}, {"media_type": "image/png", "data": JPEG}, {"media_type": "image/jpeg", "data": "!!"},
                    {"media_type": "image/jpeg", "data": pdf}, {"media_type": "application/pdf", "data": big}):
            self.assertIsNone(I.content_block(bad))

    def test_only_fixed_fields_survive(self):
        got = I.clean_fields({"event_date": "2026-11-20", "notice_end_date": "soon", "amount_rm": 1500,
                              "other_party_type": "Ali bin Abu", "document_type": "payslip", "raw_text": "x"}, TODAY)
        self.assertEqual(got, {"event_date": "2026-11-20", "notice_end_date": "", "amount_rm": 1500,
                               "other_party_type": "other", "document_type": "payslip"})


@unittest.skipIf(app is None, "boto3 not installed")
class TestRoutes(unittest.TestCase):
    def test_extract_validates_input_and_logs_no_content(self):
        client = tool("record_fields", {"event_date": "2026-11-20", "document_type": "dismissal_letter"})
        with mock.patch.object(app, "client", return_value=client), mock.patch("builtins.print") as out:
            self.assertEqual(post("/extract", {"attachment": {"media_type": "text/plain", "data": "aGk="}})[0], 400)
            client.converse.assert_not_called()
            code, body = post("/extract", {"attachment": {"media_type": "image/jpeg", "data": JPEG}})
        self.assertEqual((code, body["event_date"]), (200, "2026-11-20"))
        self.assertNotIn(JPEG, str(out.call_args_list))
        self.assertNotIn("SECRETBYTES", str(out.call_args_list))

    def test_oversized_request_is_refused(self):
        r = app.handler({"httpMethod": "POST", "path": "/extract", "body": "x" * 5_200_001})
        self.assertEqual(r["statusCode"], 413)

    def test_sabah_work_case_without_location_asks_before_calling_the_model(self):
        client = mock.Mock()
        body = {"situation": "My boss has not paid my salary", "area": "work", "ask": True}
        with mock.patch.object(app, "client", return_value=client):
            code, got = post("/analyze", body)
        self.assertEqual((code, got["needs"][0]["key"]), (200, "location"))
        client.converse.assert_not_called()

    def test_followup_uses_known_facts_and_logs_no_text(self):
        client = tool("give_followup", {"answer": [{"text": "Yes.", "fact_ids": ["CON-1", "ZZZ-1"]}]})
        with mock.patch.object(app, "client", return_value=client), mock.patch("builtins.print") as out:
            code, got = post("/followup", {"question": "SECRETWORD can I claim?", "previous_answer_summary": "s"})
        self.assertEqual((code, got["answer"][0]["fact_ids"], got["sources"][0]["id"]), (200, ["CON-1"], "CON-1"))
        self.assertNotIn("SECRETWORD", str(out.call_args_list))


class TestTemplateRoutes(unittest.TestCase):
    def test_new_routes_exist_and_are_throttled(self):
        with open(os.path.join(ROOT, "infra", "template.yaml"), encoding="utf-8") as f:
            t = f.read()
        for route in ("extract", "followup"):
            self.assertIn(f"Path: /{route}", t)
            self.assertIn(f"/~1{route}", t)


if __name__ == "__main__":
    unittest.main()

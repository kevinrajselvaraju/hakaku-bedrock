"""A photo, PDF or Word file can stand in for typing: its words come back, masked, for the person to check."""
import base64
import io
import json
import os
import sys
import unittest
import zipfile
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import intake as I  # noqa: E402

try:
    import app
except ImportError:  # boto3 missing
    app = None


def docx(body, name="word/document.xml"):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(name, "<w:document><w:body>" + body + "</w:body></w:document>")
    return {"media_type": I.DOCX, "data": base64.b64encode(out.getvalue()).decode()}


def para(*runs):
    return "<w:p>" + "".join(f'<w:r><w:t xml:space="preserve">{r}</w:t></w:r>' for r in runs) + "</w:p>"


class TestWordFiles(unittest.TestCase):
    def test_words_and_paragraphs_are_read(self):
        found = I.content_block(docx(para("You are dis", "missed &amp; owed RM1,200.") + "<w:p/>" + para("解雇")))
        self.assertEqual(found, {"text": "You are dismissed & owed RM1,200.\n解雇"})

    def test_broken_empty_or_oversized_files_are_refused(self):
        junk = {"media_type": I.DOCX, "data": base64.b64encode(b"PK not a zip").decode()}
        bomb = docx(para("a" * (I.MAX_DOCX_XML + 1)))
        for attachment in (junk, bomb, docx(""), docx(para("x"), name="other.xml")):
            self.assertIsNone(I.content_block(attachment))


@unittest.skipIf(app is None, "boto3 not installed")
class TestExtractText(unittest.TestCase):
    def post(self, attachment, answer):
        client = mock.Mock()
        client.converse.return_value = {"output": {"message": {"content": [
            {"toolUse": {"name": "record_fields", "input": answer}}]}}, "usage": {}}
        with mock.patch.object(app, "client", return_value=client), mock.patch("builtins.print") as out:
            r = app.handler({"httpMethod": "POST", "path": "/extract", "body": json.dumps({"attachment": attachment})})
        self.assertNotIn("SECRETWORD", str(out.call_args_list))
        return r["statusCode"], json.loads(r["body"]), client.converse.call_args.kwargs

    def test_word_file_is_masked_before_the_model_and_returned(self):
        code, body, sent = self.post(docx(para("SECRETWORD IC 900101-01-1234 dismissed")), {"event_date": ""})
        self.assertEqual((code, body["text"], body["text_cut"]), (200, "SECRETWORD IC [IC NUMBER] dismissed", False))
        self.assertNotIn("900101", str(sent["messages"]))
        self.assertNotIn("text", sent["toolConfig"]["tools"][0]["toolSpec"]["inputSchema"]["json"]["properties"])

    def test_photo_text_is_masked_and_cut_to_the_box(self):
        photo = {"media_type": "image/jpeg", "data": base64.b64encode(b"\xff\xd8\xffx").decode()}
        code, body, sent = self.post(photo, {"text": "SECRETWORD 012-345 6789 " + "word " * 600})
        self.assertEqual((code, body["text_cut"]), (200, True))
        self.assertLessEqual(len(body["text"]), app.MAX_DOC_TEXT)
        self.assertIn("[PHONE]", body["text"])
        self.assertIn("text", sent["toolConfig"]["tools"][0]["toolSpec"]["inputSchema"]["json"]["properties"])

    def test_summary_is_cleaned_and_readability_defaults_to_partly(self):
        photo = {"media_type": "image/jpeg", "data": base64.b64encode(b"\xff\xd8\xffx").decode()}
        summary = "A notice asking for RM2,400 by 30 November. Call 012-345 6789 or visit http://pay-now.xyz/a"
        body = self.post(photo, {"text": "x", "summary": summary})[1]
        self.assertIn("RM2,400 by 30 November", body["summary"])
        for bad in ("012-345", "pay-now"):
            self.assertNotIn(bad, body["summary"])
        self.assertEqual(body["readability"], "partly")
        self.assertEqual(self.post(docx(para("dismissed")), {"readability": "none"})[1]["readability"], "clear")

    def test_names_and_addresses_never_come_back_from_a_file(self):
        photo = {"media_type": "image/jpeg", "data": base64.b64encode(b"\xff\xd8\xffx").decode()}
        leaked = "Name: SECRETWORD\nEncik Rahman bin Ali, No. 4, Jalan Mawar, 81100 Johor Bahru"
        for attachment, answer in ((photo, {"text": leaked}), (docx(para("Name: SECRETWORD") + para("Encik Rahman bin Ali")), {})):
            text = self.post(attachment, answer)[1]["text"]
            for secret in ("SECRETWORD", "Rahman", "Mawar"):
                self.assertNotIn(secret, text)

    def test_wrong_type_of_text_from_the_model_is_ignored(self):
        photo = {"media_type": "image/jpeg", "data": base64.b64encode(b"\xff\xd8\xffx").decode()}
        self.assertEqual(self.post(photo, {"text": ["x"]})[1]["text"], "")


if __name__ == "__main__":
    unittest.main()

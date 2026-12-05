import http.client
import json
import os
import sys
import threading
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
try:
    import app
    import stream_app as S
except ModuleNotFoundError:  # boto3 not installed
    app = S = None

ANSWER = {
    "area": "work", "issue_type": "unfair_dismissal", "event_date": "", "urgency": "high",
    "rights": [{"text": 'You can say "no" \u00e9 \u4f60.', "fact_ids": []}, {"text": "Second point.", "fact_ids": []}],
    "triage": "t", "action_plan": [{"step": "s", "detail": "d"}], "agency": {"name": "n", "how": "h"},
    "documents": ["d"], "law_refs": [], "letter": "[NAME]", "whatsapp": "HAK AKU: x",
}
BODY = {"situation": "I was dismissed SECRETWORD yesterday", "area": "work", "language": "en",
        "exact_date": "2026-11-15"}


def fake_client(raw, size=7):
    client = mock.Mock()
    client.converse_stream.return_value = {"stream": [
        {"contentBlockDelta": {"delta": {"toolUse": {"input": raw[i:i + size]}}}} for i in range(0, len(raw), size)
    ] + [{"metadata": {"usage": {"inputTokens": 1, "outputTokens": 2}}}]}
    client.converse.return_value = {"output": {"message": {"content": [
        {"toolUse": {"name": "give_answer", "input": ANSWER}}]}}, "usage": {}}
    return client


@unittest.skipIf(S is None, "boto3 not installed")
class TestStream(unittest.TestCase):
    def run_events(self, raw, size):
        with mock.patch.object(app, "client", return_value=fake_client(raw, size)), \
                mock.patch("builtins.print") as out:
            ctx, error = app.prepare(BODY)
            self.assertIsNone(error)
            got = list(S.events(ctx))
        self.assertNotIn("SECRETWORD", str(out.call_args_list))
        return got

    def test_final_is_identical_to_analyze(self):
        with mock.patch.object(app, "client", return_value=fake_client("")), mock.patch("builtins.print"):
            plain = json.loads(app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(BODY)})["body"])
        got = self.run_events(json.dumps(ANSWER), 7)
        self.assertEqual(got[0], {"type": "status"})
        self.assertEqual(got[-1], {"type": "final", "data": plain})
        self.assertEqual(plain["deadline"]["last_day"], "2027-01-14")

    def test_deltas_build_the_rights_text_at_any_chunk_size(self):
        want = " ".join(r["text"] for r in ANSWER["rights"])
        for raw in (json.dumps(ANSWER), json.dumps(ANSWER, ensure_ascii=False)):
            for size in (1, 3, 11, 500):
                text = "".join(e["text"] for e in self.run_events(raw, size) if e["type"] == "delta")
                self.assertEqual(text, want, size)

    def test_model_failure_sends_error_event(self):
        self.assertEqual(self.run_events('{"rights": [', 4)[-1]["type"], "error")

    def test_server_streams_lines_and_rejects_short_text(self):
        server = S.serve(0)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            with mock.patch.object(app, "client", return_value=fake_client(json.dumps(ANSWER))), \
                    mock.patch("builtins.print"):
                for body, code, last in ((BODY, 200, "final"), ({"situation": "no"}, 400, None)):
                    c = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
                    c.request("POST", "/", json.dumps(body))
                    r = c.getresponse()
                    self.assertEqual(r.status, code)
                    lines = r.read().decode("utf-8").strip().split("\n")
                    if last:
                        self.assertEqual(json.loads(lines[-1])["type"], last)
                    c.close()
        finally:
            server.shutdown()
            server.server_close()


class TestStreamDeployment(unittest.TestCase):
    def test_streaming_is_off_by_default_and_limited(self):
        with open(os.path.join(ROOT, "infra", "template.yaml"), encoding="utf-8") as f:
            t = f.read()
        self.assertRegex(t, r"EnableStreaming:\s+Type: String\s+Default: 'false'")
        self.assertIn("ReservedConcurrentExecutions: !Ref StreamConcurrency", t)
        self.assertNotRegex(t, r"AllowOrigins:\s+- '\*'")

    def test_start_script_has_unix_line_endings(self):
        with open(os.path.join(ROOT, "backend", "run.bat"), "rb") as f:
            self.assertNotIn(b"\r", f.read())


if __name__ == "__main__":
    unittest.main()

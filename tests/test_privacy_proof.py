"""The privacy claims in docs/PRIVACY_PROOF.md, one test per claim. No AWS account is used.

A failure here means a claim is no longer true: fix the leak, never the test.
"""
import ast
import base64
import builtins
import contextlib
import io
import json
import os
import re
import sys
import unittest
import zipfile
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "kiro-audit"))
os.environ.setdefault("AWS_EC2_METADATA_DISABLED", "true")

try:
    import _harness as harness
except ImportError:  # boto3 missing
    harness = None

CANARY = "CANARY-HAKAKU-TEST-7Q2Z"
# Request fields and answer fields that carry a person's words.
PRIVATE = {"body", "event", "message", "situation", "question", "previous_answer_summary", "summary", "text", "document",
           "file", "image", "attachment", "data", "letter", "whatsapp", "rights", "rights_30s", "triage", "prompt"}
# Every kind of AWS resource the app may use. A new kind fails until someone checks whether it can hold user text.
RESOURCE_TYPES = {
    "AWS::Serverless::Api", "AWS::Serverless::Function", "AWS::Logs::LogGroup", "AWS::S3::Bucket",
    "AWS::S3::BucketPolicy", "AWS::CloudFront::OriginAccessControl", "AWS::CloudFront::Distribution",
    "AWS::CloudFront::ResponseHeadersPolicy", "AWS::Bedrock::Guardrail", "AWS::Bedrock::GuardrailVersion",
    "AWS::WAFv2::IPSet", "AWS::WAFv2::WebACL", "AWS::WAFv2::WebACLAssociation", "AWS::SNS::Topic",
    "AWS::CloudWatch::Alarm"}


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def template():
    return read("infra", "template.yaml")


def resources():
    """{logical name: (type, block)} from the Resources section of the template."""
    section = template().split("\nResources:\n", 1)[1].split("\nOutputs:\n", 1)[0]
    parts = re.split(r"(?m)^  (\w+):\n", section)[1:]
    return {name: (re.search(r"Type: (AWS::\S+)", block).group(1), block)
            for name, block in zip(parts[::2], parts[1::2])}


def log_problems(source, name="x.py"):
    """Every way a line of code could write a person's words to the log."""
    problems, tree = [], ast.parse(source)
    imported = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names}
    problems += [f"{name}: imports {m}" for m in sorted(imported & {"logging", "traceback", "warnings"})]
    for call in ast.walk(tree):
        if not (isinstance(call, ast.Call) and isinstance(call.func, ast.Name) and call.func.id == "print"):
            continue
        where = f"{name}:{call.lineno}"
        arg = call.args[0] if len(call.args) == 1 and not call.keywords else None
        if not (isinstance(arg, ast.Call) and ast.unparse(arg.func) == "json.dumps" and arg.args
                and isinstance(arg.args[0], ast.Dict)):
            problems.append(f"{where}: print() is not json.dumps of a written-out dict")
            continue
        for key, value in zip(arg.args[0].keys, arg.args[0].values):
            if not isinstance(key, ast.Constant):
                problems.append(f"{where}: a log line spreads or computes its keys")
                continue
            problems += [f"{where}: logs {what}" for what in private_parts(value)]
    return problems


def private_parts(node):
    """The private things an expression reads. body.get("consent") is fine; body.get("situation") is not."""
    if isinstance(node, ast.Call) and ast.unparse(node.func) in ("type", "len", "int", "isinstance"):
        return []  # a type name, a count or a number carries no words
    if isinstance(node, (ast.Subscript, ast.Call)):
        if isinstance(node, ast.Subscript):
            key = node.slice
        else:
            key = node.args[0] if isinstance(node.func, ast.Attribute) and node.func.attr == "get" and node.args else None
        if isinstance(key, ast.Constant) and isinstance(key.value, str):
            return [f"the field '{key.value}'"] if key.value in PRIVATE else []
    if isinstance(node, ast.Name):
        return [f"the variable '{node.id}'"] if node.id in PRIVATE or node.id == "e" else []
    return [what for child in ast.iter_child_nodes(node) for what in private_parts(child)]


class TestTemplate(unittest.TestCase):
    def test_no_database_or_queue_can_hold_user_text(self):
        kinds = {kind for kind, _ in resources().values()}
        self.assertEqual(kinds - RESOURCE_TYPES, set(), "new kind of resource: check it cannot keep user text")

    def test_only_the_stats_job_can_write_a_file_and_only_stats_json(self):
        text = template()
        self.assertNotRegex(text, r"s3:\*|Action:\s*'?\*")
        self.assertEqual(len(re.findall(r"s3:Put\w*", text)), 1)
        self.assertRegex(resources()["StatsFunction"][1],
                         r"Action: s3:PutObject\s+Resource: !Sub \$\{SiteBucket\.Arn\}/stats\.json")

    def test_every_log_group_is_deleted_after_seven_days_or_less(self):
        kinds = [kind for kind, _ in resources().values()]
        groups = {name: block for name, (kind, block) in resources().items() if kind == "AWS::Logs::LogGroup"}
        self.assertEqual(len(groups), kinds.count("AWS::Serverless::Function"), "a function has no log group of its own")
        for name, block in groups.items():
            days = re.search(r"RetentionInDays: (\d+)", block)
            self.assertIsNotNone(days, f"{name} keeps logs for ever")
            self.assertLessEqual(int(days.group(1)), 7, name)

    def test_the_gateway_and_cdn_do_not_record_requests(self):
        for setting in ("AccessLogSetting", "DataTraceEnabled", "LoggingLevel", "Logging:", "Tracing",
                        "ModelInvocationLogging", "LoggingConfiguration"):
            self.assertNotIn(setting, template(), setting)

    def test_page_connects_only_to_itself_and_its_api_when_streaming_is_off(self):
        text = template()
        allowed = re.search(r"connect-src ([^;]*);", text).group(1)
        self.assertEqual(allowed, "'self' https://${Api}.execute-api.${AWS::Region}.amazonaws.com${Stream}")
        # With streaming on, any Lambda function URL in the region is allowed too: docs say so.
        self.assertIn("Stream: !If [StreamingOn, !Sub ' https://*.lambda-url.${AWS::Region}.on.aws', '']", text)
        self.assertRegex(text, r"EnableStreaming:\s+Type: String\s+Default: 'false'")


class TestCodeNeverLogsWords(unittest.TestCase):
    def test_no_log_line_reads_a_private_field(self):
        backend = os.path.join(ROOT, "backend")
        problems = []
        for folder, _, files in os.walk(backend):
            for name in files:
                if name.endswith(".py"):
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        problems += log_problems(f.read(), name)
        self.assertEqual(problems, [])

    def test_the_log_line_check_catches_a_leak(self):
        for bad in ('print(body)', 'print(json.dumps({"q": body.get("question")}))',
                    'print(json.dumps({"s": ctx["situation"][:20]}))', 'print(json.dumps({"e": str(e)}))',
                    'print(json.dumps({**body}))', 'import logging'):
            self.assertTrue(log_problems(bad), bad)
        self.assertEqual(log_problems('print(json.dumps({"c": body.get("consent") is True, "e": type(e).__name__}))'), [])


def docx(words):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document><w:body><w:p><w:r><w:t>{words}</w:t></w:r></w:p></w:body></w:document>")
    return base64.b64encode(out.getvalue()).decode()


@unittest.skipIf(harness is None, "boto3 is not installed")
class TestCanaryNeverLeavesTheRequest(unittest.TestCase):
    """A marker goes in every field. The real handlers run; it must not be printed or written to a file."""

    def setUp(self):
        self.printed, self.written = io.StringIO(), []
        self.open = builtins.open
        self.addCleanup(harness.app._clients.clear)

    def watch(self, function):
        def spy(file, mode="r", *args, **kwargs):
            if set(mode) & set("wax+"):
                self.written.append(str(file))
            return self.open(file, mode, *args, **kwargs)

        with mock.patch.object(builtins, "open", spy), contextlib.redirect_stdout(self.printed), \
                contextlib.redirect_stderr(self.printed):
            return function()

    def assert_nothing_kept(self):
        self.assertNotIn(CANARY, self.printed.getvalue())
        self.assertEqual(self.written, [])

    def fake(self, **kwargs):
        answer = harness.answer(area="work", issue="unfair_dismissal", letter=CANARY, whatsapp=CANARY,
                                triage=CANARY, rights=[{"text": CANARY, "fact_ids": []}])
        fake = harness.FakeBedrock(answer=answer, extract={"readability": "clear"}, **kwargs)
        harness.install(fake)
        return fake

    def post(self, path, body):
        event = {"httpMethod": "POST", "path": path, "body": json.dumps(body)}
        return self.watch(lambda: harness.app.handler(event, None, harness.NOW))

    BODY = {"situation": f"I was fired yesterday. {CANARY}", "question": f"What now? {CANARY}", "language": "en",
            "previous_answer_summary": CANARY, "consent": True}

    def test_words_reach_the_model_and_are_not_logged(self):
        attachment = {"media_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                      "data": docx(f"Payslip {CANARY}")}
        for path, body in (("/analyze", self.BODY), ("/followup", self.BODY),
                           ("/extract", {"attachment": attachment, "language": "en", "consent": True})):
            fake = self.fake()
            self.assertEqual(self.post(path, body)["statusCode"], 200, path)
            self.assertIn(CANARY, str([call[2]["messages"] for call in fake.calls]), f"{path}: the test proves nothing")
        self.assert_nothing_kept()

    def test_an_error_that_quotes_the_words_is_logged_by_type_only(self):
        for path in ("/analyze", "/followup"):
            self.fake(fail=RuntimeError(CANARY))
            self.post(path, self.BODY)
        self.assertIn("RuntimeError", self.printed.getvalue())
        self.assert_nothing_kept()

    def test_odd_values_in_any_field_are_not_logged_or_crash(self):
        fields = list(self.BODY) + ["area", "exact_date", "notice_end_date", "state", "attachment", "action", "helpful"]
        for path in ("/analyze", "/followup", "/extract", "/feedback", "/event"):
            for field in fields:
                for value in (CANARY, [CANARY], {CANARY: CANARY, "media_type": CANARY, "data": CANARY}):
                    self.fake()
                    self.post(path, {**self.BODY, field: value})
        self.assert_nothing_kept()

    def test_telegram_messages_are_not_logged(self):
        import telegram

        event = {"headers": {"x-telegram-bot-api-secret-token": "s"},
                 "body": json.dumps({"message": {"text": self.BODY["situation"], "chat": {"type": "private", "id": 1},
                                                 "from": {"username": CANARY}}})}
        for fail in (None, RuntimeError(CANARY)):
            self.fake(fail=fail)
            sent = mock.Mock(side_effect=None if fail is None else OSError(CANARY))
            with mock.patch.object(telegram, "secret", return_value="s"), mock.patch.object(telegram, "send", sent):
                self.watch(lambda: telegram.handler(event))
            sent.assert_called_once()
        self.assert_nothing_kept()

    def test_the_streaming_path_does_not_log(self):
        import stream_app

        answer = json.dumps(harness.answer(letter=CANARY, rights=[{"text": CANARY, "fact_ids": []}]))
        good = {"stream": [{"contentBlockDelta": {"delta": {"toolUse": {"input": answer}}}}]}
        for result in (good, RuntimeError(CANARY)):
            fake = self.fake()
            fake.converse_stream = mock.Mock(side_effect=[result])
            ctx, error = self.watch(lambda: harness.app.prepare(dict(self.BODY), harness.NOW))
            self.assertIsNone(error)
            self.watch(lambda: list(stream_app.events(ctx)))
        self.assert_nothing_kept()


class TestBrowser(unittest.TestCase):
    def pages(self):
        for folder, _, files in os.walk(os.path.join(ROOT, "frontend")):
            for name in files:
                if name.endswith((".html", ".js", ".css")):
                    yield name, read(folder, name)

    def test_no_third_party_script_style_font_image_or_frame(self):
        load = re.compile(r"<(?:script|img|iframe|source|video|audio|embed|object)\b[^>]*\b(?:src|data)\s*=\s*[\"']?(?:https?:)?//"
                          r"|<link\b(?![^>]*rel=[\"']?(?:canonical|alternate))[^>]*href\s*=\s*[\"']?(?:https?:)?//"
                          r"|url\(\s*[\"']?(?:https?:)?//|@import\s+[\"'](?:https?:)?//|sendBeacon", re.I)
        for name, text in self.pages():
            self.assertNotRegex(text, load, name)

    def test_the_app_sets_no_cookie(self):
        for name, text in self.pages():
            self.assertNotIn("document.cookie", text, name)

    def test_only_language_theme_and_tour_stay_after_the_tab_closes(self):
        lasting = sorted(name for name, text in self.pages() if "localStorage.setItem" in text)
        self.assertEqual(lasting, ["nav.js", "theme.js", "tour.js"])

    def test_leaving_with_esc_erases_the_draft_and_the_kept_answer(self):
        page = read("frontend", "index.html")
        leave = page[page.index("function out(){try{sessionStorage.clear()"):][:600]
        for part in ("sessionStorage.clear()", "localStorage.clear()", "s['delete']('last')"):
            self.assertIn(part, leave)


if __name__ == "__main__":
    unittest.main()

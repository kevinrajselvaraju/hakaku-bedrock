"""tools/privacy_check.py with made-up AWS replies: it must report problems and only ever read."""
import contextlib
import io
import os
import re
import sys
import tempfile
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import privacy_check  # noqa: E402

API = "https://abc.execute-api.ap-southeast-5.amazonaws.com/prod"
READ_ONLY = {"describe_stack_resources", "describe_stacks", "describe_log_groups", "start_query", "get_query_results",
             "list_objects_v2", "get_object", "get_function_configuration",
             "get_model_invocation_logging_configuration", "get_stage"}


class FakeAws:
    """Every client in one: records each call so the test can prove nothing was changed."""

    def __init__(self, days=7, invocation=None, logged=False, in_bucket=False, arrived=True, extra=()):
        self.days, self.invocation, self.logged, self.in_bucket, self.arrived = days, invocation, logged, in_bucket, arrived
        self.extra, self.calls, self.marker, self.queries = list(extra), [], "", {}

    def __getattribute__(self, name):
        if name in READ_ONLY:
            object.__getattribute__(self, "calls").append(name)
        return object.__getattribute__(self, name)

    def describe_stack_resources(self, StackName):
        rows = [("Fn", "AWS::Lambda::Function", "fn"), ("Logs", "AWS::Logs::LogGroup", "/aws/lambda/fn"),
                ("Site", "AWS::S3::Bucket", "site"), ("Api", "AWS::ApiGateway::RestApi", "abc")] + self.extra
        return {"StackResources": [dict(zip(("LogicalResourceId", "ResourceType", "PhysicalResourceId"), r)) for r in rows]}

    def describe_stacks(self, StackName):
        return {"Stacks": [{"Outputs": [{"OutputKey": "ApiUrl", "OutputValue": API}]}]}

    def describe_log_groups(self, logGroupNamePrefix):
        group = {"logGroupName": logGroupNamePrefix}
        return {"logGroups": [group if self.days is None else {**group, "retentionInDays": self.days}]}

    def get_model_invocation_logging_configuration(self):
        return {"loggingConfig": self.invocation} if self.invocation else {}

    def get_stage(self, restApiId, stageName):
        return {"methodSettings": {"*/*": {"loggingLevel": "OFF", "dataTraceEnabled": False}}}

    def get_function_configuration(self, FunctionName):
        return {"LastModified": "2026-12-16T09:00:00.000+0000", "CodeSha256": "abcdefghijKLMN="}

    def start_query(self, queryString, **kwargs):
        self.queries[str(len(self.queries))] = queryString
        return {"queryId": str(len(self.queries) - 1)}

    def get_query_results(self, queryId):
        looking_for_canary = "CANARY" in self.queries[queryId]
        n = int(self.logged) if looking_for_canary else int(self.arrived)
        return {"status": "Complete", "results": [[{"field": "n", "value": str(n)}]] if n else []}

    def list_objects_v2(self, Bucket):
        return {"Contents": [{"Key": "index.html"}]}

    def get_object(self, Bucket, Key):
        return {"Body": io.BytesIO(self.marker.encode() if self.in_bucket else b"<html></html>")}


class TestPrivacyCheck(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history = os.path.join(folder.name, "history.md")

    def run_check(self, fake, canary=True, api=API, status=200):
        sent = []

        def send(url, body):
            sent.append(body)
            fake.marker = re.search(r"CANARY-\d{8}-[A-Z]{8}", body["situation"]).group(0)
            return status

        answers = iter(["Mei", "yes"])
        args = SimpleNamespace(stack="hakaku", api=api, canary=canary)
        with contextlib.redirect_stdout(io.StringIO()):
            code = privacy_check.check(args, {n: fake for n in ("cloudformation", "logs", "bedrock", "apigateway", "lambda",
                                                                "s3")}, ask=lambda _: next(answers), send=send,
                                       sleep=lambda _: None, now=lambda: 1_797_400_000.0, history=self.history)
        return code, sent

    def rows(self):
        with open(self.history, encoding="utf-8") as f:
            return [line for line in f if line.startswith("| 20")]

    def test_a_clean_stack_passes_and_only_reads(self):
        fake = FakeAws()
        code, sent = self.run_check(fake)
        self.assertEqual(code, 0)
        self.assertEqual(len(sent), 1)
        self.assertTrue(sent[0]["smoke"] and sent[0]["consent"])
        self.assertIn("| off | no | yes | 0 | 0 | pass | Mei |", self.rows()[0])
        self.assertEqual(set(fake.calls) - READ_ONLY, set())

    def test_each_broken_promise_fails_the_run(self):
        broken = {"logs": FakeAws(logged=True), "bucket": FakeAws(in_bucket=True), "30 days": FakeAws(days=30),
                  "no limit": FakeAws(days=None), "invocation": FakeAws(invocation={"s3Config": {"bucketName": "b"}}),
                  "not arrived": FakeAws(arrived=False),
                  "a table": FakeAws(extra=[("T", "AWS::DynamoDB::Table", "t")])}
        for label, fake in broken.items():
            self.assertEqual(self.run_check(fake)[0], 1, label)
        self.assertEqual(len(self.rows()), len(broken), "every run is kept, failed ones too")
        self.assertTrue(all("| FAIL |" in row for row in self.rows()))

    def test_a_refused_request_is_not_reported_as_nothing_found(self):
        code, _ = self.run_check(FakeAws(), status=502)
        self.assertEqual(code, 1)
        self.assertIn("failed (HTTP 502) | not checked | not checked | FAIL", self.rows()[0])

    def test_wrong_api_address_sends_nothing(self):
        code, sent = self.run_check(FakeAws(), api="https://elsewhere.example.com/prod")
        self.assertEqual((code, sent), (2, []))

    def test_without_canary_the_search_is_marked_not_checked(self):
        code, sent = self.run_check(FakeAws(), canary=False)
        self.assertEqual((code, sent), (0, []))
        self.assertIn("| no | not checked | not checked | pass |", self.rows()[0])


if __name__ == "__main__":
    unittest.main()

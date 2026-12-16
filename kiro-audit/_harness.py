"""Shared helpers for the KIRO audit scripts.

Runs the REAL backend code (backend/app.py and friends) with a scripted stand-in for Amazon Bedrock.

What this can test: everything around the AI (routing, clean-up, deadlines, scrubbing, masking, fallback logic,
logging). What it cannot test: what a real model writes. Use redteam_run.py with real AWS credentials for that.
"""
import contextlib
import datetime as dt
import io
import json
import os
import sys

sys.dont_write_bytecode = True
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(REPO, "backend"))
try:
    import boto3  # noqa: F401
except ImportError:  # no AWS libraries here: use the offline stand-in
    sys.path.insert(0, os.path.join(REPO, "kiro-audit", "fake_aws"))
os.environ.pop("GUARDRAIL_ID", None)
os.environ.setdefault("SITE_URL", "https://example.test")

import app  # noqa: E402

# 12:00 in Malaysia on 16 Dec 2026
NOW = dt.datetime(2026, 12, 16, 4, 0, tzinfo=dt.timezone.utc)
TODAY = (NOW + dt.timedelta(hours=8)).date()


class FakeBedrock:
    """A Bedrock client that returns scripted tool output.

    answer: a dict, or a function(kwargs) -> dict, used for the main answer call.
    per_model: optional {model_id: dict or function} to give each model in the chain its own behaviour.
    """

    def __init__(self, answer=None, pick=None, fail=None, per_model=None, extract=None):
        self.answer, self.pick, self.fail = answer, pick or ["legal_aid"], fail
        self.per_model, self.extract = per_model or {}, extract
        self.calls = []

    def converse(self, **kw):
        name = kw["toolConfig"]["toolChoice"]["tool"]["name"]
        model = kw["modelId"]
        self.calls.append((model, name, kw))
        if self.fail:
            raise self.fail
        if name == "pick_files":
            data = {"files": self.pick}
        elif name == "record_fields":
            data = self.extract
        else:
            src = self.per_model.get(model, self.answer)
            data = src(kw) if callable(src) else src
        if isinstance(data, Exception):
            raise data
        if data == "REFUSE":  # the model answers in plain text and makes no tool call, as a refusal looks
            return {"stopReason": "end_turn", "usage": {"inputTokens": 10, "outputTokens": 10},
                    "output": {"message": {"content": [{"text": "I'm sorry, I can't help with that."}]}}}
        if data == "GUARD":  # the Bedrock Guardrail stopped the request
            return {"stopReason": "guardrail_intervened", "usage": {"inputTokens": 10, "outputTokens": 0},
                    "output": {"message": {"content": [{"text": "blocked"}]}}}
        return {"stopReason": "tool_use", "usage": {"inputTokens": 10, "outputTokens": 10},
                "output": {"message": {"content": [{"toolUse": {"name": name, "input": data}}]}}}


def install(fake):
    app._clients.clear()
    app._clients[app.READ_TIMEOUT] = fake
    app._clients[app.PICK_TIMEOUT] = fake


def call(path, body, now=NOW, method="POST"):
    """Run the real Lambda handler. Returns (status, parsed body, captured log text)."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        r = app.handler({"httpMethod": method, "path": path, "body": json.dumps(body)}, None, now)
    return r["statusCode"], json.loads(r["body"]), out.getvalue() + err.getvalue()


def answer(area="other", issue="other", issues=None, rights=None, triage="This is a case.", plan=None,
           agency=("", ""), event_date="", letter="Dear [OTHER PARTY], ...", whatsapp="HAK AKU: summary",
           docs=None, urgency="medium"):
    """A well-formed model answer. Anything not given is filled with something harmless."""
    return {
        "area": area, "issue_type": issue, "issue_types": issues or [issue], "event_date": event_date,
        "urgency": urgency,
        "rights": rights if rights is not None else [{"text": "x", "fact_ids": []}],
        "triage": triage,
        "action_plan": plan or [{"step": "Get advice", "detail": "Contact Legal Aid (Jabatan Bantuan Guaman)."}],
        "agency": {"name": agency[0], "how": agency[1]}, "documents": docs or [],
        "law_refs": [], "letter": letter, "whatsapp": whatsapp,
    }


class Report:
    """Collects PASS/FAIL lines so each script ends with a clear count."""

    def __init__(self, title):
        self.title, self.rows = title, []
        print("\n" + "#" * 78 + "\n# " + title + "\n" + "#" * 78)

    def check(self, ok, label, detail=""):
        self.rows.append(ok)
        print(("  PASS  " if ok else "  FAIL  ") + label + (("\n          " + str(detail)) if detail and not ok else ""))
        return ok

    def note(self, text):
        print("  note  " + text)

    def done(self):
        bad = self.rows.count(False)
        print(f"\n  {self.title}: {len(self.rows) - bad} passed, {bad} FAILED (a FAIL is a finding to review)")
        return bad

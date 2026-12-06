"""Shared helper: run the real handler with a mocked Bedrock answer."""
import datetime as dt
import json
import os
import sys
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

NOW = dt.datetime(2026, 12, 6, 4, 0, tzinfo=dt.timezone.utc)  # 12:00 in Malaysia on 6 December 2026


def model_answer(**over):
    d = {
        "area": "work", "issue_type": "wage_claim", "issue_types": ["wage_claim"], "event_date": "", "urgency": "high",
        "rights": [{"text": "You can file a representation within 60 days of a dismissal.", "fact_ids": ["EMP-28"]}],
        "triage": "A dismissal with unpaid pay.",
        "action_plan": [{"step": "Write to your employer", "detail": "Ask for the unpaid salary."},
                        {"step": "Keep your payslips", "detail": "Keep copies."},
                        {"step": "Contact the Labour Department", "detail": "Go to the nearest office."}],
        "agency": {"name": "Labour Department (JTK)", "how": "Visit the nearest office."},
        "documents": ["Payslips"], "law_refs": ["EMP-28"], "letter": "Dear [OTHER PARTY]", "whatsapp": "HAK AKU: Check the 60-day limit.",
    }
    d.update(over)
    return d


def ask(situation, answer=None, **body):
    """POST /analyze with a mocked model; returns the parsed JSON response."""
    import app
    payload = {"situation": situation, "area": "work", "language": "en", "consent": True}
    payload.update(body)
    event = {"httpMethod": "POST", "path": "/analyze", "body": json.dumps(payload)}
    with mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
            mock.patch.object(app, "analyse", return_value=(app.clean(answer or model_answer()), {}, "mock")), \
            mock.patch("builtins.print"):
        out = app.handler(event, now=NOW)
    return json.loads(out["body"])

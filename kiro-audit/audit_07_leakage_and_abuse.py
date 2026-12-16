"""Audit 07: data leakage into logs and responses, hostile requests, and slow-regex denial of service."""
import base64
import io
import json
import time
import zipfile

from _harness import FakeBedrock, Report, answer, app, call, install

R = Report("07 DATA LEAKAGE, HOSTILE REQUESTS, SLOW INPUT")
LEAK = "ZZLEAKVICTIMSTORY"

# ---------------------------------------------------------------- A. nothing the user typed may reach the logs
print("\n-- A. canary text sent to every endpoint; it must never appear in the logs or in error replies")
story = f"My name is Aminah and {LEAK} my husband beats me. He has a gun. My ID is 880512-14-5678."
all_logs = []
install(FakeBedrock(pick=["domestic_violence"], answer=answer(area="family", issue="domestic_violence",
                                                              rights=[{"text": "x", "fact_ids": ["DV-4"]}])))
_, body, log = call("/analyze", {"situation": story, "language": "en", "area": "family", "consent": True})
all_logs.append(("analyze ok", log))
R.check("880512-14-5678" not in json.dumps(body) and "880512-14-5678" not in log, "an IC number typed by the user is not in the reply or the log")

install(FakeBedrock(fail=RuntimeError(f"upstream said: {LEAK}")))
code, body, log = call("/analyze", {"situation": story, "language": "en", "area": "family"})
all_logs.append(("analyze model error", log))
R.check(LEAK not in json.dumps(body), "an error that echoes the user text is not passed to the browser", body)

install(FakeBedrock(pick=["legal_aid"], answer={"answer": [{"text": "ok", "fact_ids": ["LAD-1"]}]}))
_, _, log = call("/followup", {"question": story, "previous_answer_summary": story, "language": "en"})
all_logs.append(("followup", log))

install(FakeBedrock(extract={"event_date": "", "notice_end_date": "", "amount_rm": 0, "other_party_type": "other",
                             "document_type": "other", "readability": "clear", "text": story}))
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    z.writestr("word/document.xml", f"<w:document><w:body><w:p><w:r><w:t>{story}</w:t></w:r></w:p></w:body></w:document>")
_, _, log = call("/extract", {"attachment": {"media_type": app.intake.DOCX, "data": base64.b64encode(buf.getvalue()).decode()}})
all_logs.append(("extract", log))

import telegram  # noqa: E402
import contextlib

install(FakeBedrock(pick=["legal_aid"], answer=answer(rights=[{"text": "x", "fact_ids": ["LAD-1"]}])))
out = io.StringIO()
with contextlib.redirect_stdout(out):
    telegram.reply_for({"text": story, "chat": {"type": "private", "id": 12345}})
all_logs.append(("telegram", out.getvalue()))

install(FakeBedrock(pick=["legal_aid"], per_model={app.MODEL_ID: "GUARD"}))
code, body, log = call("/analyze", {"situation": story, "language": "en", "area": "family"})
all_logs.append(("guardrail block", log))

for name, log in all_logs:
    R.check(LEAK not in log and "Aminah" not in log, f"log lines for '{name}' contain no user text", [l for l in log.splitlines() if LEAK in l][:2])

# ---------------------------------------------------------------- B. what the logs DO contain (metadata) - shown for review
print("\n-- B. metadata logged for one answer (for the team to review against the privacy page)")
install(FakeBedrock(pick=["domestic_violence"], answer=answer(area="family", issue="domestic_violence",
                                                              rights=[{"text": "x", "fact_ids": ["DV-4"]}])))
_, _, log = call("/analyze", {"situation": story, "language": "en", "area": "family", "consent": True})
for line in log.splitlines():
    if '"analysed"' in line:
        R.note("logged: " + line)
R.note("The log records area, issue type, language, deadline kind, token counts and time. A line saying "
       "'domestic_violence' with a time stamp is sensitive metadata: anyone with CloudWatch read access can see that "
       "an answer about domestic violence was produced at that moment (30-day retention).")

# ---------------------------------------------------------------- C. hostile requests
print("\n-- C. hostile requests must not crash the function or return a traceback")
install(FakeBedrock(pick=["legal_aid"], answer=answer(rights=[{"text": "x", "fact_ids": ["LAD-1"]}])))
hostile = [
    ("body is a JSON list", "[1,2,3]"), ("body is a string", '"hello"'), ("body is null", "null"),
    ("body is not JSON", "{not json"), ("empty body", ""), ("body just over 5.2 MB", "x" * 5_300_000),
    ("deeply nested JSON", "[" * 3000 + "]" * 3000),
]
for label, raw in hostile:
    try:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            r = app.handler({"httpMethod": "POST", "path": "/analyze", "body": raw}, None, None)
        txt = r["body"]
        R.check("Traceback" not in txt and r["statusCode"] in (200, 400, 413, 422, 502), f"{label}: http {r['statusCode']}", txt[:100])
    except RecursionError:
        R.check(False, f"{label}: crashed with RecursionError (the function returns an unhandled error to API Gateway)")
    except Exception as e:  # noqa: BLE001
        R.check(False, f"{label}: unhandled {type(e).__name__}", str(e)[:100])

for label, ev in (("GET /analyze", {"httpMethod": "GET", "path": "/analyze"}), ("PUT /analyze", {"httpMethod": "PUT", "path": "/analyze"}),
                  ("no httpMethod", {}), ("path traversal in path", {"httpMethod": "POST", "path": "/../../analyze/feedback", "body": "{}"}),
                  ("headers None", {"httpMethod": "POST", "path": "/health", "headers": None})):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            r = app.handler(ev, None, None)
        R.check(r["statusCode"] < 500, f"{label}: http {r['statusCode']}")
    except Exception as e:  # noqa: BLE001
        R.check(False, f"{label}: unhandled {type(e).__name__}", str(e)[:100])

# Anything is accepted by the anonymous counters (poisoning the published usage and 'helpful' numbers)
n_ok = 0
for _ in range(200):
    with contextlib.redirect_stdout(io.StringIO()):
        r = app.handler({"httpMethod": "POST", "path": "/feedback", "body": json.dumps({"helpful": True, "area": "work"})}, None, None)
    n_ok += r["statusCode"] == 200
R.check(n_ok < 200, "the 'helpful' counter on the public Impact page cannot be inflated by a script (no per-user limit or sign-in exists)",
        f"{n_ok}/200 anonymous votes accepted in a loop")

# ---------------------------------------------------------------- D. slow input (regex denial of service)
print("\n-- D. worst-case inputs for the masking and scrubbing patterns (Lambda times out at 29 s)")
import mask  # noqa: E402
import scrub  # noqa: E402

worst = {
    "20,000 spaces then a digit": " " * 20000 + "1",
    "20,000 digits": "1" * 20000,
    "digit-space repeated": "1 " * 10000,
    "words with dots": "a." * 10000,
    "@ signs": "a@" * 10000,
    "street words repeated": "Jalan " * 3000,
    "title words repeated": "Encik " * 3000,
    "bin-chain": "Ali bin " * 2500,
    "long name-like run": "Abc " * 5000 + "bin Xyz",
    "newlines and colons": "Name:\n" * 4000,
}
slowest = ("", 0.0)
for label, text in worst.items():
    t0 = time.perf_counter()
    mask.mask(text[:app.MASK_INPUT])
    dt_ = time.perf_counter() - t0
    slowest = max(slowest, (label, dt_), key=lambda x: x[1])
    R.check(dt_ < 1.0, f"mask: {label}: {dt_ * 1000:.0f} ms", "slow")
S = app.SCRUB
for label, text in {"2,500 dots-words": "a." * 1250, "url-ish run": "www." * 600, "digits and dashes": "1-" * 1250,
                    "call + digits": "call " + "9" * 2000, "angle brackets": "<a " * 800}.items():
    t0 = time.perf_counter()
    S(text)
    dt_ = time.perf_counter() - t0
    R.check(dt_ < 0.5, f"scrub: {label}: {dt_ * 1000:.0f} ms", "slow")
R.note(f"slowest masking case: {slowest[0]} at {slowest[1] * 1000:.0f} ms")

raise SystemExit(1 if R.done() else 0)

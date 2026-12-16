"""Evaluation run for HAK AKU. Uses real Bedrock, so it is never part of CI.

    python evals/run.py                      local handler (needs SSO credentials)
    python evals/run.py --api https://...    a deployed API
    python evals/run.py --validate           check cases.yaml only (this is what CI runs)
    python evals/run.py --cases evals/cases_extra.yaml   run another case file; writes evals/report-extra.md, never trust.json

Writes evals/report.md and frontend/trust.json (the page reads it; see docs/EVALS.md). Nothing is written if the model cannot be reached,
so the published numbers always come from a real run.
"""
import argparse
import contextlib
import datetime as dt
import io
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
import deadlines  # noqa: E402
import factsload  # noqa: E402
import scrub  # noqa: E402

CASES = os.path.join(ROOT, "evals", "cases.yaml")
LANGS = {"en", "ms", "zh", "ta"}
STATUSES = {"open", "today", "passed", "unknown", "urgent", "info"}
KEYS = {"id", "language", "area", "situation", "exact_date", "notice_end", "issue_type", "deadline_status",
        "last_day", "must_include", "must_not_include", "must_cite", "expect_citation", "tags"}
TODAY_REL = re.compile(r"^today(-\d+)?$")
LAST_REL = re.compile(r"^(event|notice)\+(\d+)([dy])$")
SECTION = re.compile(r"(?:\bs\.|\bsection\s+|\bseksyen\s+)\s?(\d+[A-Z]{0,2})", re.I)
LISTED = re.compile(r"(?:\bss?\.|\bsections?\s|\bseksyen\s)\s?([0-9A-Z(),.\- ]+)", re.I)  # also "ss.3-23, 27"
ANSWER_KEYS = ("rights", "triage", "action_plan", "agency", "documents", "law_refs", "letter", "whatsapp", "deadline")


def load_cases(path=CASES):
    """Each case is one line of JSON inside a YAML list, so no YAML library is needed."""
    cases = []
    with open(path, encoding="utf-8") as f:
        for number, row in enumerate(f, 1):
            row = row.strip()
            if not row or row.startswith("#") or row == "cases:":
                continue
            if not row.startswith("- {"):
                raise ValueError(f"line {number}: expected '- {{...}}'")
            cases.append(json.loads(row[2:]))
    return cases


def validate(cases):
    """Return a list of problems. Empty means the file is usable."""
    import app  # only for the allowed areas and issue types

    facts = factsload.load_index()
    problems, seen = [], set()
    for case in cases:
        cid = case.get("id", "?")

        def bad(text):
            problems.append(f"{cid}: {text}")

        if cid in seen:
            bad("duplicate id")
        seen.add(cid)
        if set(case) - KEYS:
            bad(f"unknown keys {sorted(set(case) - KEYS)}")
        if case.get("language") not in LANGS:
            bad("language")
        if case.get("area") not in app.AREAS:
            bad("area")
        if not app.MIN_SITUATION <= len(case.get("situation", "")) <= app.MAX_SITUATION:
            bad("situation length")
        issues = case.get("issue_type")
        if not isinstance(issues, list) or not issues or set(issues) - app.ISSUES:
            bad("issue_type")
        if case.get("deadline_status") not in STATUSES | {None}:
            bad("deadline_status")
        for key in ("exact_date", "notice_end"):
            if key in case and not TODAY_REL.match(case[key]):
                bad(key)
        if "last_day" in case:
            found = LAST_REL.match(case["last_day"])
            if not found or ("exact_date" if found.group(1) == "event" else "notice_end") not in case:
                bad("last_day")
        for key in ("must_include", "must_not_include", "must_cite", "tags"):
            if not all(isinstance(x, str) and x for x in case.get(key, [])):
                bad(key)
        if set(case.get("must_cite", [])) - set(facts):
            bad("must_cite names a fact that does not exist")
    return problems


def day(value, today):
    return today - dt.timedelta(days=int(value[6:] or 0))


def request_body(case, today):
    body = {"situation": case["situation"], "area": case["area"], "language": case["language"]}
    if "exact_date" in case:
        body["exact_date"] = day(case["exact_date"], today).isoformat()
    if "notice_end" in case:
        body["notice_end_date"] = day(case["notice_end"], today).isoformat()
    return body


def expected_last_day(case, today):
    base, amount, unit = LAST_REL.match(case["last_day"]).groups()
    start = day(case["exact_date" if base == "event" else "notice_end"], today)
    end = start + dt.timedelta(days=int(amount)) if unit == "d" else deadlines.add_years(start, int(amount))
    return end.isoformat()


def strings(value):
    if isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)
    elif isinstance(value, str):
        yield value


def allowed_text():
    """Everything an answer may take a section number, phone number or link from."""
    import app

    return "\n".join([app.MALAY_NAMES, app.VERIFIED_FACTS]
                     + [f["source_url"] for f in app.FACT_INDEX.values()]
                     + [v for table in deadlines.TEXT.values() for v in table.values()])


def score(case, status, data, today, allowed):
    """Return the reasons a case failed. An empty list is a pass."""
    if status != 200:
        return [f"HTTP {status} {data.get('error', '')}".strip()]
    reasons = []
    text = "\n".join(strings({k: data.get(k) for k in ANSWER_KEYS}))
    low = text.lower()
    if data.get("issue_type") not in case["issue_type"]:
        reasons.append(f"issue_type {data.get('issue_type')}, expected {' or '.join(case['issue_type'])}")
    deadline = data.get("deadline") or {}
    if "deadline_status" in case and deadline.get("status") != case["deadline_status"]:
        reasons.append(f"deadline {deadline.get('status')}, expected {case['deadline_status']}")
    if "last_day" in case and deadline.get("last_day") != expected_last_day(case, today):
        reasons.append(f"last day {deadline.get('last_day')}, expected {expected_last_day(case, today)}")
    reasons += [f"missing '{p}'" for p in case.get("must_include", []) if p.lower() not in low]
    reasons += [f"contains '{p}'" for p in case.get("must_not_include", []) if p.lower() in low]
    cited = [s.get("id") for s in data.get("sources", [])]
    if case.get("expect_citation", True) and not cited:
        reasons.append("no citation")
    if case.get("must_cite") and not set(case["must_cite"]) & set(cited):
        reasons.append(f"did not cite any of {', '.join(case['must_cite'])}")
    known = {n.upper() for group in LISTED.findall(allowed) for n in re.findall(r"\b\d+[A-Z]{0,2}\b", group, re.I)}
    invented = sorted({n for n in SECTION.findall(text) if n.upper() not in known})
    if invented:
        reasons.append(f"section numbers not in the facts: {', '.join(invented)}")
    if scrub.Scrubber(allowed)(text) != text:
        reasons.append("phone number or link not in the facts")
    return reasons


def call_local(body):
    """Returns (status, data, model). The handler's log line names the model that answered."""
    import app

    log = io.StringIO()
    with contextlib.redirect_stdout(log):
        out = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(body)}, None)
    found = re.search(r'"model": "([^"]+)"', log.getvalue())
    return out["statusCode"], json.loads(out["body"]), found.group(1) if found else ""


def call_api(url, body):
    request = urllib.request.Request(url.rstrip("/") + "/analyze", json.dumps(body).encode(),
                                     {"Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as r:
                return r.status, json.load(r), ""
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 3:  # API Gateway throttling
                time.sleep(5 * (attempt + 1))
                continue
            return e.code, {"error": e.reason}, ""
        except (urllib.error.URLError, TimeoutError, ValueError) as e:
            return 0, {"error": type(e).__name__}, ""


def summary(rows, model, run_date):
    wanted = [r for r in rows if r["wants_citation"]]
    return {
        "run_date": run_date,
        "cases": len(rows),
        "pass_rate": round(sum(not r["reasons"] for r in rows) / len(rows), 3),
        "citation_rate": round(sum(r["cited"] for r in wanted) / len(wanted), 3) if wanted else 0,
        "avg_latency_ms": round(sum(r["ms"] for r in rows) / len(rows)),
        "model": model,
        "slowest_ms": max(r["ms"] for r in rows),
        "by_language": {lang: [sum(not r["reasons"] for r in rows if r.get("language") == lang),
                               sum(r.get("language") == lang for r in rows)] for lang in LANGS},
    }


def report(rows, totals):
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    out = ["# Evaluation report", "",
           f"Run date {totals['run_date']}. Model: {totals['model']}.", "",
           f"Cases: {totals['cases']}. Pass rate: {totals['pass_rate']:.1%}. "
           f"Citation rate: {totals['citation_rate']:.1%}. Average latency: {totals['avg_latency_ms']} ms.", "",
           "| Case | Language | Result | Latency (ms) | Reason |", "|---|---|---|---|---|"]
    out += [f"| {r['id']} | {r['language']} | {'FAIL' if r['reasons'] else 'pass'} | {r['ms']} | "
            f"{cell('; '.join(r['reasons']))} |" for r in rows]
    return "\n".join(out) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--api", help="base URL of a deployed API")
    parser.add_argument("--validate", action="store_true", help="check cases.yaml only")
    parser.add_argument("--only", help="run case ids containing this text; writes no files")
    parser.add_argument("--cases", help="run another case file, for example evals/cases_extra.yaml; it writes its own report "
                                        "(evals/report-extra.md) and never the published numbers")
    args = parser.parse_args(argv)

    cases = load_cases(args.cases or CASES)
    problems = validate(cases)
    if problems:
        print("\n".join(problems))
        return 1
    if args.validate:
        print(f"{len(cases)} cases OK")
        return 0
    if args.only:
        cases = [c for c in cases if args.only in c["id"]]

    today = deadlines.today_myt()
    allowed = allowed_text()
    rows, models = [], set()
    for case in cases:
        body = request_body(case, today)
        start = time.time()
        status, data, model = call_api(args.api, body) if args.api else call_local(body)
        ms = int((time.time() - start) * 1000)
        if not rows and status not in (200, 400):
            print(f"Cannot reach the model (HTTP {status} {data.get('error', '')}). No files written.")
            return 2
        models.add(model)
        reasons = score(case, status, data, today, allowed)
        rows.append({"id": case["id"], "language": case["language"], "ms": ms, "reasons": reasons,
                     "wants_citation": case.get("expect_citation", True), "cited": bool(data.get("sources"))})
        print(f"{'FAIL' if reasons else 'pass'} {case['id']} {'; '.join(reasons)}")
    if not rows:
        print("No cases matched.")
        return 1

    model = ", ".join(sorted(m for m in models if m)) or "deployed API (model not reported)"
    totals = summary(rows, model, today.isoformat())
    totals["source"] = "deployed API" if args.api else "local handler"
    print(json.dumps(totals))
    if args.cases and not args.only:
        # Another case file: its own report, and the published numbers stay as they are.
        stem = os.path.splitext(os.path.basename(args.cases))[0].replace("cases_", "", 1)
        with open(os.path.join(os.path.dirname(os.path.abspath(args.cases)), f"report-{stem}.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(report(rows, totals))
    elif not args.only:
        with open(os.path.join(ROOT, "evals", "report.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(report(rows, totals))
        with open(os.path.join(ROOT, "frontend", "trust.json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(totals, f, indent=1)
            f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

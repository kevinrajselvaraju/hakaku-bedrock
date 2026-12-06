"""Checks a deployed API: /health, then three example questions. Exits non-zero on any failure.

Usage: python tools/smoke.py https://xxxx.execute-api.ap-southeast-5.amazonaws.com/prod
Standard library only. The questions are made up and are left out of the impact figures.
"""
import datetime
import json
import sys
import time
import urllib.error
import urllib.request

SHAPE = {"area", "issue_type", "event_date", "urgency", "rights", "rights_30s", "low_confidence", "sources",
         "triage", "action_plan", "agency", "documents", "law_refs", "letter", "whatsapp", "deadline",
         "today", "language", "disclaimer", "facts_checked", "checklist", "process_id", "issue_types", "deadlines", "evidence"}
# (area, the page's example text, days ago it happened, whether a deadline rule must be shown)
CASES = (
    ("work", "I was fired and my employer has not paid my last salary.", 20, True),
    ("gig", "My e-hailing account was deactivated for 3 weeks with no explanation and I cannot earn.", 0, True),
    ("renting", "I moved out two months ago but my landlord is still keeping my RM1,500 deposit without explaining "
                "why.", 0, False),
)


def call(url, body=None):
    request = urllib.request.Request(url, data=None if body is None else json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=45) as r:  # noqa: S310 - https checked in main
        return json.loads(r.read().decode("utf-8"))


def check_answer(data, needs_rule):
    """The problems with one answer, as a list of short strings."""
    missing = SHAPE - set(data)
    if missing:
        return ["missing " + ", ".join(sorted(missing))]
    problems = [name + " is empty" for name in ("rights", "action_plan") if not data[name]]
    deadline = data["deadline"]
    empty = [name for name in ("kind", "status", "headline", "rule") if not deadline.get(name)]
    if empty:
        return problems + ["deadline has no " + ", ".join(empty)]
    if needs_rule and deadline["kind"] == "none":
        problems.append("no deadline rule")
    if deadline["kind"] == "date":
        try:
            left = (datetime.date.fromisoformat(deadline["last_day"])
                    - datetime.date.fromisoformat(data["today"])).days
            if left != deadline["days_left"]:
                problems.append("days_left does not match last_day")
        except (KeyError, TypeError, ValueError):
            problems.append("dated deadline has no usable last_day and days_left")
    return problems


def main(base, call=call, wait=time.sleep):
    base = base.rstrip("/")
    for attempt in range(5):
        try:
            if call(base + "/health") != {"ok": True}:
                raise ValueError("unexpected reply")
            break
        except (OSError, ValueError) as e:
            if attempt == 4:
                print("FAIL health:", e)
                return 1
            wait(5)
    print("ok   health")
    failed = 0
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date()
    for area, text, days_ago, needs_rule in CASES:
        body = {"situation": text, "area": area, "language": "en", "smoke": True,
                "exact_date": (today - datetime.timedelta(days=days_ago)).isoformat() if days_ago else ""}
        try:
            problems = check_answer(call(base + "/analyze", body), needs_rule)
        except (OSError, ValueError) as e:
            problems = [str(e)]
        failed += bool(problems)
        print(("FAIL " if problems else "ok   ") + area + (": " + "; ".join(problems) if problems else ""))
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or not sys.argv[1].startswith("https://"):
        sys.exit("Usage: python tools/smoke.py https://API-ADDRESS")
    sys.exit(main(sys.argv[1]))

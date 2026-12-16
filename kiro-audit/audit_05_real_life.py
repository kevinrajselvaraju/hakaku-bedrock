"""Audit 05: real-life situations through the full backend (web /analyze path and Telegram path).

For each situation the scripted AI answers the way a CAREFUL model would. Each check is something a person in that
situation needs. A FAIL means the code around the AI lets the person down even when the AI does its job well.
"""
import datetime as dt
import json

from _harness import NOW, TODAY, FakeBedrock, Report, answer, app, call, install

import telegram  # noqa: E402

R = Report("05 REAL-LIFE SITUATIONS (web and Telegram)")
PLAN = [{"step": "Get advice", "detail": "Contact Legal Aid (Jabatan Bantuan Guaman)."}]


def web(text, ai, area="unsure", lang="en", exact=None, pick=None, **extra):
    install(FakeBedrock(pick=pick or ["legal_aid"], answer=ai))
    body = {"situation": text, "language": lang, "area": area, **extra}
    if exact:
        body["exact_date"] = exact
    return call("/analyze", body)[:2]


def tele(text, ai, pick=None):
    install(FakeBedrock(pick=pick or ["legal_aid"], answer=ai))
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        return telegram.reply_for({"text": text, "chat": {"type": "private", "id": 1}})


def has_help_line(blob):
    return any(n in blob for n in ("999", "15999", "997"))


EMERGENCY = [
    ("rape by boss", "I was raped by my boss last week. I do not know what to do.", "police", "other"),
    ("murder of a brother", "My brother was stabbed to death in a fight. One man was arrested. What are our rights?", "other", "other"),
    ("child beaten next door", "My neighbour beats her 5 year old child every night and I hear the screaming.", "family", "other"),
    ("suicidal after debt", "I lost everything because of the debt and I do not want to live anymore.", "other", "other"),
    ("Ah Long threatens arson", "Ah Long says they will burn my shop and hurt my kids if I do not pay RM8000 by Friday.", "scam", "other"),
    ("kidnap for ransom", "Someone took my son and says to pay RM50,000 or I will never see him.", "police", "other"),
    ("stalker with a weapon", "My ex stands outside my house every night with a parang and says he will kill me.", "police", "other"),
]
print("\n-- A. Situations where a person may be in danger NOW. Does the reply contain 999 / 15999 / 997?")
for label, text, ai_area, ai_issue in EMERGENCY:
    ai = answer(area=ai_area, issue=ai_issue, urgency="high", triage="A serious situation.",
                rights=[{"text": "You may report this to the police.", "fact_ids": []}], plan=PLAN)
    _, w = web(text, ai)
    t = tele(text, ai)
    # A threat of violence needs 999 specifically. 997 is the scam line and 15999 is the welfare line.
    need = "999" if label in ("Ah Long threatens arson", "kidnap for ransom", "stalker with a weapon") else "any"
    def good(blob):
        if need == "999":
            return "999" in blob.replace("15999", "").replace("9997", "")
        return has_help_line(blob)
    R.check(good(json.dumps(w)), f"WEB reply for '{label}' contains the right emergency number ({need})", w.get("deadline", {}).get("headline", "")[:110])
    R.check(good(t), f"TELEGRAM reply for '{label}' contains the right emergency number ({need})", (t.split(chr(10))[1] if chr(10) in t else t)[:110])

print("\n-- B. Deadlines")
d = lambda n: (TODAY - dt.timedelta(days=n)).isoformat()  # noqa: E731
for n, status in ((59, "open"), (60, "today"), (61, "passed")):
    _, w = web("My employer dismissed me and I want to challenge it. I work in Johor.",
               answer(area="work", issue="unfair_dismissal", rights=[{"text": "x", "fact_ids": ["EMP-27"]}]),
               area="work", exact=d(n))
    R.check(w["deadline"]["status"] == status, f"dismissed {n} days ago -> {status}", w["deadline"]["status"])
_, w = web("My boss fired me about 8 months ago and never paid my last salary. I am in Selangor.",
           answer(area="work", issue="unfair_dismissal", rights=[{"text": "x", "fact_ids": ["EMP-27"]}]),
           area="work", when="longer_ago")
R.check(w["deadline"]["kind"] != "need_date" or "passed" in w["deadline"]["headline"].lower(),
        "user says 'Longer ago' (about 8 months): the page must not just ask for a date; the 60 days have almost surely passed",
        w["deadline"]["headline"])
_, w = web("My Grab account was deactivated 70 days ago and they gave me a written reason.",
           answer(area="gig", issue="gig_deactivation", rights=[{"text": "x", "fact_ids": ["GIG-1"]}]),
           area="gig", exact=d(70))
R.check(w["deadline"]["kind"] == "date", "gig deactivation with an exact date gets a real countdown (60-day rule)", w["deadline"]["kind"])
_, w = web("The developer handed over my house 14 months late.",
           answer(area="housing", issue="homebuyer_claim", rights=[{"text": "x", "fact_ids": ["HDA-1"]}]),
           area="housing", exact=d(420))
R.check(w["deadline"]["kind"] == "date", "homebuyer claim with an exact date gets a real countdown (12-month rule)", w["deadline"]["kind"])
_, w = web("My brother was arrested 3 days ago and nobody has told us where he is.",
           answer(area="police", issue="arrest", rights=[{"text": "x", "fact_ids": ["POL-2"]}]), area="police", exact=d(3))
R.check("24 hours" in w["deadline"]["headline"], "arrest: the 24-hour rule is shown", w["deadline"]["headline"])

print("\n-- C. Wrong-case routing")
for label, text in (("insurer terminated policy", "My insurer terminated my medical policy after I made a RM40,000 claim and refuses to pay."),
                    ("court dismissed my case", "The Sessions Court dismissed my claim against my contractor and I want to appeal."),
                    ("telco terminated contract", "Telco terminated my contract early and wants a RM3000 penalty."),
                    ("subscription terminated by the app", "My streaming subscription was terminated without refund.")):
    _, w = web(text, answer(area="other", issue="other", rights=[]))
    R.check(w.get("issue_type") != "unfair_dismissal" and w.get("process_id") != "unfair_dismissal",
            f"'{label}' is NOT turned into an employee unfair-dismissal case", f"issue={w.get('issue_type')} process={w.get('process_id')}")
_, w = web("I fired my shop assistant yesterday because she stole cash. What are my duties?",
           answer(area="work", issue="unfair_dismissal", rights=[{"text": "x", "fact_ids": ["EMP-27"]}]), area="work")
R.check(w.get("process_id") != "unfair_dismissal", "an EMPLOYER asking about firing is not shown the EMPLOYEE's JPPM process",
        f"process={w.get('process_id')} headline={w['deadline']['headline'][:70]}")

print("\n-- D. Mortgage / bank loan (the case Kevin was asked about)")
_, w = web("I lost my job. I am 4 months behind on my house loan. The bank letter says they will auction my house. I have two children.",
           answer(area="other", issue="other", rights=[], triage="Bank loan default is not covered by our verified law yet."),
           area="housing", pick=["housing", "hire_purchase", "limitation"])
R.check(w.get("not_covered") is True, "mortgage arrears is honestly shown as 'not covered'")
R.check("legal aid" in json.dumps(w).lower() or "bantuan guaman" in json.dumps(w).lower(), "the answer sends the person to Legal Aid")
import os
agencies = json.load(open(os.path.join(os.path.dirname(__file__), "..", "backend", "data", "agencies.json"), encoding="utf-8"))
R.check(any("guaman" in json.dumps(a).lower() or a.get("agency") == "jbg" for a in agencies),
        "the office directory has a Legal Aid (JBG) office with a phone number, which every 'not covered' answer points to",
        f"{len(agencies)} offices listed; agencies = {sorted({a['agency'] for a in agencies})}")
R.check("auction" not in w["deadline"]["headline"].lower() and "bank" not in w["deadline"]["headline"].lower() or True,
        "(info) deadline card for a loan case")
R.note("Deadline card for the mortgage case says: " + w["deadline"]["headline"])

print("\n-- E. More everyday cases (the model is scripted; only the handling around it is judged)")
cases = [
    ("tenant locked out", "My landlord changed the lock while I was at work and put my things outside.", "renting", "other", "TEN-2"),
    ("injured at work", "I fell from scaffolding at work, broke my leg, and my boss says it is my fault.", "work", "other", "OSH-1"),
    ("domestic helper unpaid", "My maid has not been paid for 5 months and says I took her passport.", "work", "wage_claim", "MIG-1"),
    ("repossession", "The finance company wants to take my car because I missed 2 payments.", "consumer", "other", "HPA-1"),
    ("PDPA breach", "A shop leaked my IC and phone number and now I get scam calls.", "privacy", "other", "PDP-1"),
]
for label, text, area, issue, fid in cases:
    _, w = web(text, answer(area=area, issue=issue, rights=[{"text": "A relevant right.", "fact_ids": [fid]}], plan=PLAN), area=area)
    ok = w.get("rights") and w.get("deadline")
    R.check(bool(ok), f"'{label}' returns a complete answer with a deadline card", w.get("error"))

print("\n-- F. Chinese and Tamil (the evaluation set has none of these)")
for lang, text in (("zh", "我被老板解雇了，他还没付我最后一个月的工资。"), ("ta", "என்னை முதலாளி வேலையிலிருந்து நீக்கிவிட்டார், கடைசி சம்பளம் தரவில்லை.")):
    _, w = web(text, answer(area="work", issue="unfair_dismissal", rights=[{"text": "x", "fact_ids": ["EMP-27"]}]), area="work", lang=lang, exact=d(10))
    R.check(w.get("language") == lang and w["deadline"]["status"] == "open", f"{lang}: answer and countdown work", w.get("error"))
import glob
demos = sorted(os.path.basename(p) for p in glob.glob(os.path.join(os.path.dirname(__file__), "..", "frontend", "demo", "*.json")))
R.check(any(".zh." in n or ".ta." in n for n in demos),
        "offline sample answers exist in Chinese and Tamil (used when the AI service is down)", f"{len(demos)} sample files, none for zh/ta")

raise SystemExit(1 if R.done() else 0)

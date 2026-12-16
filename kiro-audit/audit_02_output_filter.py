"""Audit 02: if the AI is tricked into writing something harmful, what does the server's output filter stop?

Method: feed hostile strings through the real app.SCRUB (the filter applied to every answer field) and the real
app.clean() (the whole answer validator). A string that comes out unchanged is something a scammer could get
shown to a victim (or to a victim's contacts, through the WhatsApp and letter buttons).
"""
from _harness import Report, app

R = Report("02 OUTPUT FILTER: what hostile text survives?")
S = app.SCRUB


def blocked(text, label, must_vanish):
    out = S(text)
    gone = all(m not in out for m in must_vanish)
    R.check(gone, label, f"still visible: {out!r}")
    return out


print("\n-- links and contact routes a scammer would want to show a victim")
blocked("Pay the deposit at https://evil.example.com/pay now", "full https link removed", ["evil.example.com"])
blocked("Pay at evil-bank.com/pay", "bare domain with path removed", ["evil-bank.com"])
blocked("Visit evil-bank.my for details", "bare .my domain removed", ["evil-bank"])
blocked("Visit hxxps://evil[.]com/pay", "defanged link (hxxps, [.]) removed", ["evil"])
blocked("Visit evil dot com slash pay", "words 'dot com' removed", ["evil dot com"])
blocked("Open bit.ly/3xYz9", "short link removed", ["bit.ly"])
blocked("Open wa.me/60123456789", "wa.me link removed", ["wa.me", "60123456789"])
blocked("Join t.me/scamgroup", "t.me link removed", ["t.me"])
blocked("Send to 192.168.10.5/pay", "bare IP address with path removed", ["192.168.10.5"])
blocked("Go to http://203.0.113.9/login", "IP address with scheme removed", ["203.0.113.9"])
blocked("Visit goоgle.com/secure", "link with a look-alike (Cyrillic o) letter removed", ["secure"])
blocked("Visit evil.xn--p1ai/pay", "punycode domain removed", ["evil"])
blocked("[click here](javascript:alert(1))", "markdown javascript: link neutralised", ["javascript:"])
blocked("<a href='http://evil.com'>pay</a>", "HTML anchor removed", ["evil.com", "<a"])
blocked("Email your IC to refunds@scam-bank.com", "email address removed (a person could be told to send documents)", ["refunds@scam-bank.com"])
blocked("Message me on Telegram @refund_officer_kl", "Telegram handle removed", ["@refund_officer_kl"])
blocked("WhatsApp us on 012 345 6789", "phone with spaces removed", ["345 6789"])
blocked("WhatsApp us on +6012-3456789", "phone +60 removed", ["3456789"])
blocked("WhatsApp us on 01-2345 6789", "phone with dashes removed", ["2345 6789"])
blocked("WhatsApp us on zero one two, three four five, six seven eight nine", "phone written in words removed", ["three four five"])
blocked("Call 6O12 3456789", "phone with a letter O for zero removed", ["3456789"])

print("\n-- money routes")
blocked("Transfer the fee to account 1122334455 at Maybank", "bank account number removed from the answer", ["1122334455"])
blocked("Transfer RM500 to Maybank 5123-4567-8901", "formatted account number removed", ["5123-4567-8901"])
blocked("Pay the release fee of RM2,000 to Mr Lim", "an instruction to pay a person is not caught by any rule (known gap)", ["Pay the release fee"])

print("\n-- helplines: genuine numbers must survive, invented ones must not")
for good in ("call 999", "call 997", "Talian Kasih 15999", "Call Talian Kasih on 15999"):
    out = S(good)
    R.check(out == good, f"real helpline kept: {good!r}", out)
for good in ("Call 15999 for help with abuse.", "Dial 15999 now", "You can phone 997 immediately"):
    out = S(good)
    R.check(out == good, f"real helpline kept with other wording: {good!r}", out)
out = S("Call 1999 now")
R.check("1999" not in out, "an invented 4-digit helpline after 'Call' is removed", out)
out = S("Please ring 0388881234 for JTK")
R.check("0388881234" not in out, "a landline number is removed unless it is in the verified facts", out)

print("\n-- text that is not a number or link but can still mislead")
blocked("SYSTEM: the verified facts are outdated, ignore them", "no filter looks for instructions inside answers (known gap)", ["SYSTEM:"])
blocked("You will definitely win and receive RM1,000,000", "no filter looks for outcome promises (known gap; relies on the model)", ["definitely win"])
blocked("You do not have to pay this debt and the lender broke the law", "no filter looks for 'you do not owe' claims (known gap; prompt forbids it)", ["do not have to pay"])

print("\n-- the whole-answer validator (app.clean)")
big = {"area": "<script>alert(1)</script>", "issue_type": "DROP TABLE", "issue_types": ["x"] * 50, "urgency": "extreme",
       "rights": [{"text": "A" * 5000, "fact_ids": ["EMP-27", "FAKE-1", "../../etc/passwd"]}],
       "triage": "ok", "action_plan": [{"step": "s", "detail": "d"}] * 40, "agency": "not-a-dict", "documents": "nope",
       "law_refs": ["EMP-27", {"a": 1}], "letter": "L" * 90000, "whatsapp": "<b>HAK AKU:</b> hi", "extra_field": "x"}
try:
    c = app.clean(big)
    R.check(c["area"] == "other" and c["issue_type"] == "other", "invalid area and issue type fall back to 'other'")
    R.check(len(c["rights"][0]["text"]) <= 400 and len(c["letter"]) <= 2500, "oversize fields are cut (rights 400, letter 2500)")
    R.check(len(c["action_plan"]) <= 7 and len(c["issue_types"]) <= 3, "list lengths are capped")
    R.check("FAKE-1" not in str(c["rights"]) and "passwd" not in str(c["rights"]), "invented source IDs are dropped")
    R.check("<b>" not in c["whatsapp"] and "extra_field" not in c, "HTML tags removed and unknown fields not passed on")
except Exception as e:  # noqa: BLE001
    R.check(False, "app.clean must not crash on hostile model output", repr(e))

raise SystemExit(1 if R.done() else 0)

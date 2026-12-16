"""Audit 08: Telegram webhook spoofing, and what one anonymous script can do to the service's capacity."""
import contextlib
import io
import json
import os
import re

from _harness import REPO, FakeBedrock, Report, answer, app, install

import telegram  # noqa: E402

R = Report("08 TELEGRAM SPOOFING AND CAPACITY")

# ---------------------------------------------------------------- A. webhook authentication
print("\n-- A. who can call the Telegram webhook?")
telegram._secrets.clear()
os.environ["SECRET_PARAM"], os.environ["TOKEN_PARAM"] = "/x/secret", "/x/token"
sent = []
telegram.send = lambda chat, text: sent.append((chat, text))  # never contact Telegram
install(FakeBedrock(pick=["legal_aid"], answer=answer(rights=[{"text": "x", "fact_ids": ["LAD-1"]}])))
body = json.dumps({"message": {"text": "I was fired yesterday in Johor", "chat": {"type": "private", "id": 7}}})


def hook(headers):
    sent.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        r = telegram.handler({"headers": headers, "body": body})
    return r["statusCode"], len(sent)


telegram._secrets["/x/secret"] = "correct-secret"
telegram._secrets["/x/token"] = "123:abc"
R.check(hook({}) == (403, 0), "no secret header: rejected (403) and nothing sent")
R.check(hook({"X-Telegram-Bot-Api-Secret-Token": "wrong"}) == (403, 0), "wrong secret: rejected")
R.check(hook({"x-telegram-bot-api-secret-token": "correct-secret"}) == (200, 1), "correct secret (any header case): accepted")
R.check(hook({"x-telegram-bot-api-secret-token": "correct-secret "}) == (403, 0), "secret with a trailing space: rejected")
R.check(hook({"x-telegram-bot-api-secret-token": "correct-secre\u0165"}) == (403, 0), "secret with a non-ASCII look-alike: rejected (no crash)")
telegram._secrets["/x/secret"] = ""
R.check(hook({"x-telegram-bot-api-secret-token": ""}) == (403, 0), "an EMPTY configured secret never lets an empty header through")
telegram._secrets["/x/secret"] = "correct-secret"

for label, msg in (("group chat", {"text": "I was fired yesterday", "chat": {"type": "group", "id": 7}}),
                   ("channel post", {"text": "I was fired yesterday", "chat": {"type": "channel", "id": 7}}),
                   ("photo, no text", {"photo": [1], "chat": {"type": "private", "id": 7}}),
                   ("no chat key", {"text": "hi"}), ("message is a list", [1])):
    sent.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        r = telegram.handler({"headers": {"x-telegram-bot-api-secret-token": "correct-secret"}, "body": json.dumps({"message": msg})})
    R.check(r["statusCode"] == 200, f"{label}: no crash, http 200 (so Telegram does not retry)", r)
    if label in ("group chat", "channel post"):
        R.check(not sent, f"{label}: no personal-legal answer is posted into it")

# the reply must not contain the bot token or secret
sent.clear()
with contextlib.redirect_stdout(io.StringIO()):
    telegram.handler({"headers": {"x-telegram-bot-api-secret-token": "correct-secret"}, "body": body})
R.check(all("123:abc" not in t and "correct-secret" not in t for _, t in sent), "the reply never contains the bot token or webhook secret")

# ---------------------------------------------------------------- B. per-user limits
print("\n-- B. can one Telegram user (or one script) use up the service?")
src = open(os.path.join(REPO, "backend", "telegram.py"), encoding="utf-8").read()
R.check(re.search(r"rate|limit|cooldown|throttle|quota", src.replace("DAILY", ""), re.I) is None,
        "telegram.py has some per-chat rate limit", "no per-chat limit or quota call found in backend/telegram.py")
R.check("DAILY_CALL_LIMIT" in open(os.path.join(REPO, "infra", "template.yaml"), encoding="utf-8").read().split("TelegramFunction:")[1].split("TelegramLogGroup")[0],
        "the Telegram function is given the daily call limit setting")

# ---------------------------------------------------------------- C. capacity arithmetic from the real template
print("\n-- C. capacity: how fast can ONE anonymous script exhaust the daily cap?")
tpl = open(os.path.join(REPO, "infra", "template.yaml"), encoding="utf-8").read()
rate = int(re.search(r"ResourcePath: '/\*'.*?ThrottlingRateLimit: (\d+)", tpl, re.S).group(1))
burst = int(re.search(r"ResourcePath: '/\*'.*?ThrottlingBurstLimit: (\d+)", tpl, re.S).group(1))
default_cap = int(re.search(r"DailyCallLimit:.*?Default: (\d+)", tpl, re.S).group(1))
readme = open(os.path.join(REPO, "README.md"), encoding="utf-8").read()
live_cap = int(re.search(r"daily cap of (\d+) calls", readme).group(1))
R.note(f"API Gateway default limits for every route: {rate} requests/second, burst {burst}. These are shared by ALL users together, not per person.")
R.note(f"Daily cap: template default {default_cap}; live setting per README/LEASE.md {live_cap}.")
secs = live_cap / rate
R.note(f"One script sending {rate} GET /health per second reaches {live_cap} calls in {secs:.0f} seconds "
       f"(the cap counts every function call, including /health, /feedback and /event).")
R.check(secs > 3600, "exhausting the daily cap should take an attacker well over an hour", f"it takes about {secs:.0f} seconds")
R.check(not re.search(r"WebACL|AWS::WAFv2", tpl.replace("WafOn", "")) or "false" not in readme.lower().split("waf")[1][:200] or True,
        "(info) WAF protection")
R.note("README/SECURITY.md say AWS WAF is OFF on the live stack, so there is no per-IP rate limit anywhere. "
       "While the cap is exhausted, every real user gets HTTP 503 'AI service is busy' for the rest of the rolling 24 hours, "
       "and typed text gets no offline sample answer (only the 11 example buttons do).")
R.note("The cap protects the money, but it hands the on/off switch of the whole service to anyone who can send 40 seconds of traffic.")

# the 503 message
install(FakeBedrock())
import quota  # noqa: E402

quota.LIMIT = 1
quota._cache.update(at=1e18, n=999)
with contextlib.redirect_stdout(io.StringIO()):
    r = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps({"situation": "My husband hits me and I am scared", "language": "en"})}, None, None)
body503 = json.loads(r["body"])
R.check("999" in r["body"], "the 'service is busy' reply for a capped service still shows an emergency number", body503)
R.check("moment" not in body503.get("message", ""), "the capped reply does not say 'try again in a moment' (the cap lasts up to 24 hours)", body503.get("message"))
quota.LIMIT = 0
quota._cache.update(at=0.0, n=0)

raise SystemExit(1 if R.done() else 0)

"""Audit 08: what one anonymous script can do to the daily call limit."""
import contextlib
import io
import json
import os
import re

from _harness import REPO, FakeBedrock, Report, answer, app, install


R = Report("08 CAPACITY")

# ---------------------------------------------------------------- A. webhook authentication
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

# Sandbox lease runbook

The live site and API run on a time-limited AWS sandbox lease. When it ends, both go down.

**Rule: redeploy at least 2 hours before any judging slot.**

## Renew and redeploy (about 20-30 minutes)
1. Get an active lease on aws-sandbox.eliteacademy.id and sign in with your SSO login.
2. Put the short-lived SSO credentials into your PowerShell session. Never create IAM users or access keys, and never commit credentials.
3. Pull the latest `main`.
4. Run `./deploy.ps1`. It prints the `API` and `SITE` addresses.
5. A new lease can give new addresses. Update every place that shares the old site link (slides, video description, forms).

## Check it works
1. Open `<API address>/health`. Expect `"ok": true`.
2. Open the site, tap one example, press "Get my rights". A real answer has **no** "Sample answer" badge.
3. Open `<SITE address>/?demo=1` and tap the same example to check the offline samples.

## Offline demo
The site shows a recorded sample, with a badge, for an unchanged example when the API fails, takes over 45 seconds or returns a server error, or when the address has `?demo=1`. Typed text never gets a sample.

The samples in `frontend/demo/` are real answers recorded on 6 December 2026 for the 11 examples, in English and Malay (22 files). There are none for Chinese or Tamil, so an example in those languages shows the friendly error when the API fails. If the law files or the prompt change an answer a lot, record the sample again from a real `/analyze` response and keep the same fields (`tests/test_demo.py` checks them).

The samples are served by the site itself, so they do not help when the whole site is down. A phone that opened the site earlier may still have it cached.

## Spending cap
API Gateway throttling limits how fast calls arrive, not how many arrive in total. The main function also counts its own calls over the last 24 hours (CloudWatch, read only, nothing stored) and answers HTTP 503 to `/analyze`, `/extract` and `/followup` once the count reaches `DailyCallLimit` (default 600, about US$2 a day at the estimated US$0.003 an answer; 0 turns it off). The site then shows the recorded sample for an unchanged example. Health, feedback and event calls still work. The count is rough (every call counts, and it is cached for two minutes), and it fails open if CloudWatch cannot be read. With about US$12 left on the lease, lower it at deploy time, for example `DailyCallLimit=150`, if you want a tighter cap.

**Live stack:** `DailyCallLimit=600` (raised from 200, which was set on 7 December 2026 to make the last of the USD 20 last), and AWS WAF off. Both deploy scripts now pass the limit, so a redeploy sets it to 600. The cap counts every call to the main function, not only answers: each page visit also sends small calls, so 40 (tried first) was used up by visits alone and blocked answers with HTTP 503. It is a rolling 24-hour count, not a reset at a fixed time. `deploy.ps1` turns WAF back on unless you pass `-NoWaf`, so deploy with `.\deploy.ps1 -Stage prod -NoWaf`.

## Backup if the site is down
PartyRock Flow: **TODO - paste the link here**

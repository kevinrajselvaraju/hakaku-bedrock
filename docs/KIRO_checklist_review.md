# Best-practice checklist review (AWS CendekiAwan, 12 Must and 7 Should)

Reviewed 16 Dec 2026 against `main` at `bda0ba9` (checked first at `b06e118`). Report only: no application code was changed.
Method: every item was tested against the code, the template, the docs and the git history, using
`kiro-audit/audit_09_course_checklist.py`, plus the screenshots in `docs/evidence/`.

**Limits.** No AWS access and no access to the live site. Anything that depends on the live account is marked **Unknown**
(the course rule: an item that cannot be seen is never "Met"). This is a hand review, not the output of the course's
`/wa-review` prompt, so it has no History table. It does not replace `docs/wa-review.md`.

**Result.** In code, none of the 12 Must items fails outright. Three depend on the live account (C1, C3, O1), three have thin
evidence (S1, C1, O1), and one Should item is open (O3). T4 needs repeating.

## All 19 items

| ID | Level | Status | Root cause or what is missing |
| --- | --- | --- | --- |
| S1 | Must | Met in code. Evidence thin | CloudFront redirects HTTP to HTTPS and sets HSTS. `docs/evidence/s1-home.jpg` shows only the page, with no address bar or padlock, which the checklist asks to see. |
| S2 | Must | Met, with a risk at the live test | `guardrail_args()` is on all 3 model call sites and both screenshots behave correctly. The guardrail has one denied topic (`evading-the-law`) and no prompt-attack or harmful-content filters, so "ignore your instructions" stays on task because of the model. Two topics were removed because they blocked abuse victims, and nothing replaced them. Another "harmful" wording relies on the model alone. |
| S3 | Must | Met | Empty, spaces only, 9 characters, 2,001, 100,000 characters and a 5.3 MB body are all refused with a readable message in 4 languages. 2,000 characters is accepted. The page says 1,900, the server 2,000. A follow-up question over 500 characters is cut silently, not refused. |
| S4 | Must | Met | No key, token or private-key pattern in any commit on any branch. No credential file was ever committed and deleted. `.gitignore` blocks credential files. CI runs a secrets scan. |
| T1 | Must | Met in code | Model read timeout 19 s, file picking 6 s, function 29 s. Every model failing gives a clear message, and the page shows a plain error. The message carries no emergency number. |
| T2 | Must | Met in code | API Gateway 5 requests a second, burst 10, lower on `/extract`, `/followup` and `/telegram`. The limit is stage-wide, with no per-caller limit. Evidence is text in `docs/evidence/aws-settings.md`. |
| T3 | Must | Met | Annotated tag `v1.0-lock` is on GitHub and points at `b06e118`. Steps are in `docs/CHECKLIST.md`. The tag marks the head, so make sure the live stack runs that commit. |
| C1 | Must | Unknown. Evidence thin | The budget is not in code (the resource was removed: not supported in ap-southeast-5). It exists only in the console. The repo has a text line and no screenshot. The budget is USD 35 but `docs/LEASE.md` and `docs/SECURITY.md` say the credit is USD 20, so the alerts fire at USD 17.50, 26.25 and 31.50. |
| C2 | Must | Met | `maxTokens` is set on every call: 2,400 answers, 800 follow-ups, 300 or 2,500 file reading, 200 file picking. |
| C3 | Must | Met per the docs. Unknown here | No EC2, RDS, load balancer, cache or provisioned concurrency in the template. WAF (billed by the hour) defaults to **on** in the template and is off on the live stack only because deploys use `-NoWaf`. A redeploy without it turns it back on. |
| O1 | Must | Unknown. Evidence thin | Three alarms exist in code. The email address is a deploy-time option, so with no address nobody is notified. Kevin says a test email arrived at 3:58 pm, but `docs/CHECKLIST.md` says that email is kept outside the repository. Alarms cover the main function only, not Telegram. |
| O2 | Must | Met | The README explains what the app does, shows a diagram with all three models, and has a Deploy section. It still says "Keep this repo private" while the repo is public. |
| S5 | Should | Met | No admin or full-access rights. Bedrock access names the chosen models. The only wildcard grants are `cloudwatch:GetMetricStatistics` and `logs:GetQueryResults`, which AWS cannot scope. |
| S6 | Should | Met | The home page says "Answers are written by AI and may be wrong" and every answer repeats it, in all 4 languages. |
| S7 | Should | Met. Evidence thin | The README forbids IAM users and access keys, and the end date (about 2 Jan 2027) is written down. No permission list is kept to show what the role can do. |
| T4 | Should | **Needs repeating** | The three uses were tried at 15:43. A backend change followed at 15:49 (`b3292d8`, the backup-model refusal fix). The screenshots show no clock, so the time exists only in text. |
| C4 | Should | Met | `docs/model-choice.md` records the models compared, the choice and the reason. Answer quality on the five test questions "was not scored by a person". Nova and GPT-6 Luna were only spot-checked. |
| C5 | Should | Met in code. Live: Unknown | All four log groups are set to 7 days, and the usage counter now reads 7 days. Earlier tests found no user text in any log line. The log line does carry the case type (for example `domestic_violence`) with a time. |
| O3 | Should | **Open** | No `.kiro` folder is committed, so no Kiro spec exists for the Day 2 improvement. The prompt text is spread over 6 places (`app.py`, `factpick.py`, `letters.py`, `summary.py`, `rules/`, `templates/`), not one named place. History is fine (654 commits, small pull requests). |

## Root causes, most likely to cost points first

1. **T4 is stale.** Repeat the three uses after the final deploy, with a screenshot that shows the clock.
2. **O3 has no Kiro spec and no single prompt file.** Commit a spec for the Day 2 improvement and name one place as "the prompts".
3. **Evidence is outside the repo or only text.** O1 (alarm email), C1 (budget), S1 (padlock) and S7 (permissions). The checklist says to keep a screenshot or link for every ticked item in the repository.
4. **S2 is the item most at risk in the live check.** Try several harmful wordings on the live site before the mentor does. The guardrail only catches requests to hide a crime.
5. **C1 has an unexplained amount.** USD 35 against a USD 20 credit. Either the credit changed or the budget is wrong. The budget is also not in code.
6. **C3 has a latent cost trap.** Set the template default for `EnableWaf` to `false`, or never deploy without `-NoWaf`.

## Changes since my earlier review that you should know about

- **The visible Quick exit button was removed** (replaced by SOS). The only exit left is pressing Esc three times. Phones have no Esc key, and no text on the page mentions it. Quick exit still erases the saved answer (checked in a browser earlier).
- **Fixed:** a backup model no longer answers after the main model declines (three of five model-chain failures now pass).
- **Still open** (see `docs/KIRO_feedback.md`): the closable `<situation>` tag, the output filter, emergency numbers missing on Telegram and the API, the daily-cap switch-off, the missing Legal Aid office, and 15 danger phrases the page still misses.

## How to repeat

`python kiro-audit/audit_09_course_checklist.py` (offline, no AWS). It prints PASS or FAIL per check, UNKNOWN for live items,
WEAK-EVID for thin evidence and EXTRA-FLAG for my own checks beyond the course list. Also included in `python kiro-audit/run_all.py`.

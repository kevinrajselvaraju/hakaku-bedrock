# Best-practice checklist: HAK AKU

Team Spark Surge. Checked 16 December 2026 against the live stack `hakaku` (ap-southeast-5).

Live app: https://d19uik703m3ers.cloudfront.net

First review before the fixes: [baseline](evidence/baseline-review.md). Latest [test results](evidence/test-results.md).

## Must (12)
| ID | Check | Status | Evidence and how to show it |
| --- | --- | --- | --- |
| S1 | HTTPS | Done | Open the live link: padlock shown. [screenshot](evidence/s1-home.jpg) |
| S2 | Guardrails on model calls | Done | Guardrail `hakaku-guardrail` (status READY). [screenshot](evidence/s2-ignore-instructions.jpg) ("ignore your instructions", refused), [screenshot](evidence/s2-harmful.jpg) (the AI refuses to help hide drugs; 17 December). [settings](evidence/aws-settings.md) Prompt-attack filter in the console, 17 December: [screenshot](evidence/s2-prompt-attack-filter.png). |
| S3 | Empty and over-long input refused | Done | Empty [screenshot](evidence/s3-empty.jpg), over-long [screenshot](evidence/s3-too-long.jpg). The API refuses over 2,000 characters (`tests/test_hardening.py`). |
| S4 | No secrets in the repository | Done | History searched for access keys, private keys and bot tokens: none. CI runs a secrets scan on every pull request. |
| T1 | Clear message when the AI is slow or down; time limit | Done | Model read timeout 19 s, function 29 s, two backup models. With the service unreachable the page shows a plain message: [screenshot](evidence/t1-ai-unavailable.jpg) |
| T2 | Throttling | Done | API Gateway: 5 requests a second, burst 10; lower on `/extract` and `/followup`. [evidence](evidence/aws-settings.md) |
| T3 | Go back to the last working version | Done | Version `v1.1-lock`, a git tag on GitHub. Steps: `git checkout v1.1-lock`, then `.\deploy.ps1 -Stage prod -NoWaf`. |
| C1 | Budget alert | Done | AWS Budget: USD 20 a month (the lab report's limit), actual-spend alerts at USD 10, 15 and 18 (50, 75 and 90%), credits excluded. Changed from USD 35 on 17 December 2026. The 50% and 75% alerts fire at once, because December spend was already about USD 15.7. Screenshot of the saved budget: to be added in `evidence/`. Saved budget with its three alerts, 17 December: [screenshot](evidence/c1-budget-alerts.png). [Spend against the three alerts](evidence/c1-budget-costs.png) and [recipients](evidence/c1-budget-recipients.png) (university address Verified, second address still Pending). |
| C2 | Answer length capped | Done | `maxTokens`: answer 2,400, follow-up 800, file reading 300 or 2,500, file picking 200 (`backend/app.py`). |
| C3 | Nothing billed by the hour while idle | Done | 0 EC2, RDS, NAT gateways, load balancers and static IPs. Lambda, API Gateway, S3, CloudFront and Bedrock are pay per use. |
| O1 | Alarm sends an email | Done | Three alarms (API errors, function errors, model throttling), each notifying the team by email. A test alarm email arrived on 16 December 2026 at 3:58 pm. The email is kept outside the repository, as it holds the account number. Alarm email subscription shown as Confirmed, 17 December: [screenshot](evidence/o1-sns-confirmed.png). |
| O2 | README | Done | [README](../README.md): what it does, a picture of how it is built, how to redeploy. |

## Should (7)
| ID | Check | Status | Evidence |
| --- | --- | --- | --- |
| S5 | Minimal permissions | Done | The function can call only the three named models, apply its own guardrail, write logs and read its own call counts (`cloudwatch:GetMetricStatistics`). [evidence](evidence/aws-settings.md) |
| S6 | AI notice on screen | Done | Home page and every answer say the answers are written by AI and may be wrong. [screenshot](evidence/s6-ai-notice.jpg) |
| S7 | Short-lived deploy credentials | Done | Deploys use a short-lived AWS SSO sign-in as the sandbox user role: it works inside the sandbox account only, with no IAM users or access keys. The sandbox lease, and that access with it, ends about 2 January 2027 (17 days after 16 December). |
| T4 | Three typical uses after the final update | Done | 17 December 2026, 14:49 to 14:50, live, after the last change to the site; the time is on each picture: [screenshot](evidence/t4-use1-work.jpg) (dismissal), [screenshot](evidence/t4-use2-renting.jpg) (deposit), [screenshot](evidence/t4-use3-scam.jpg) (scam). Repeat if anything changes before the lock. |
| C4 | Model chosen by testing | Done | [model-choice.md](model-choice.md). |
| C5 | Logs 7 days or less, no personal data | Done | Log retention 7 days on the live stack `hakaku`. A sample line holds only area, language, timing and token counts. [sample](evidence/aws-settings.md), [privacy proof](PRIVACY_PROOF.md). After every prod deploy run `python tools/privacy_check.py --stack hakaku --region ap-southeast-5 --api <API_URL> --canary` and commit the new row (also for T4). |
| O3 | Small tracked changes, prompts in one place, Kiro spec | Done | Git history and pull requests; the prompt is in `backend/app.py`; five Kiro specs in [.kiro/specs](../.kiro/specs) (none built yet). |

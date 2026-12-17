# Well-Architected review: Spark Surge, HAK AKU

Date: 2026-12-17 06:46 UTC (T3, T4 updated 06:51 UTC) · Commit: 0220d54 · Account: redacted (team sandbox, SSO role; IDs stay out of the repo) · Region: ap-southeast-5 (confirmed)

## Summary
- Must items: 12 of 12 Met · Passes: Yes
- Should items: 7 of 7 Met
- Since the last review: 4 improved (S2, O1, S7, T4), 0 got worse
- Live checks for 14.30: S1, S2, S3 (mentors try the app); T4 is run by the team
- Scope: read-only AWS commands and repository files. No tests or app requests were run for this review.

## Top 5 fixes
No item is open. These are two risks worth fixing.
1. **C1: Money and alert email** (Must, Met with a risk, effort S)
   - Problem: USD 15.72 of 20 was spent; one of two alert emails is still unverified.
   - Fix: Verify the second address. Avoid large test runs before judging.
2. **S2: Harmful requests are now refused by the AI only** (Must, Met with a risk, effort S)
   - Problem: No denied topic or harm filter is on; only prompt-attack and personal-data filters.
   - Fix: Before judging, try one harmful request in Malay. Say why the topic filter went.

Also needed to pass: none.

## Safe
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| S1 | Must | Met | `template.yaml:323` redirect-to-https | - | same |
| S2 | Must | Met | `app.py:613,838`, `stream_app.py:49`; guardrail READY, PROMPT_ATTACK | See fix 2 | improved |
| S3 | Must | Met | `app.py:137-138,672-676` refuses empty and over-long | - | same |
| S4 | Must | Met | No AWS keys in history; `.gitignore`; gitleaks `ci.yml:67` | - | same |
| S5 | Should | Met | Live role: invoke model, apply guardrail, metrics read, logs | - | same |
| S6 | Should | Met | `frontend/index.html:396` AI notice | - | same |
| S7 | Should | Met | SSO only, 0 IAM users; README gives 2 Jan 2027 | - | improved |

## Stable
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| T1 | Must | Met | `app.py:33,52` 19 s timeout, one attempt; `t1-ai-unavailable.jpg` | - | same |
| T2 | Must | Met | Live stage: 5 per second, burst 10; uploads tighter | - | same |
| T3 | Must | Met | Tag `v1.1-lock` (0220d54, the live code); `README.md:282` steps | - | same |
| T4 | Should | Met | `t4-use*.jpg`, 17 Dec 14:49-14:50, after the last deploy | - | improved |

## Cost-controlled
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| C1 | Must | Met | Budget USD 20, alerts 50/75/90%, credits excluded | See fix 1 | same |
| C2 | Must | Met | `app.py:604-608` sets `maxTokens` | - | same |
| C3 | Must | Met | 0 EC2, NAT, RDS, load balancers; one app stack | - | same |
| C4 | Should | Met | `docs/model-choice.md` | - | same |
| C5 | Should | Met | Two log groups, 7 days; sample log has no text | - | same |

## Documented
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| O1 | Must | Met | 3 alarms with actions; SNS email Confirmed; `o1-sns-confirmed.png` | - | improved |
| O2 | Must | Met | README: purpose, diagrams, redeploy steps | - | same |
| O3 | Should | Met | 759 commits; prompt in `app.py`; five specs in `.kiro/specs/` | - | same |

## Unknown items: what to show us
- C3: listing provisioned throughput was refused by the sandbox; the Bedrock console page would show it.

## Questions for the team
- S2: The review guide expects content filters. Is the prompt-attack filter alone enough for your mentors?

## History
| Date | Commit | Must Met | Should Met |
|---|---|---|---|
| 2026-12-17 (account checked, after guardrail change) | 0220d54 | 12/12 | 7/7 |
| 2026-12-17 (budget set to USD 20) | 611f388 | 10/12 | 5/7 |
| 2026-12-17 (updated with team CloudShell output) | 611f388 | 9/12 | 5/7 |
| 2026-12-17 | 611f388 | 8/12 | 5/7 |

# Well-Architected review: Spark Surge, HAK AKU

Date: 2026-12-17 04:15 UTC · Commit: 611f388 · Account: not checked (no AWS credentials on this machine) · Region: ap-southeast-5 (from code, not confirmed in the account)

## Summary
- Must items: 9 of 12 Met · Passes: Not yet
- Should items: 5 of 7 Met
- Since the last review: 1 improved (C3), 0 got worse
- Live checks for 14.30: S1, S2, S3 (mentors try the app); T4 is run by the team
- Scope: `aws sts get-caller-identity` failed with NoCredentials. Repository evidence only, plus command output the team pasted from AWS CloudShell on 2026-12-17 (marked "team CloudShell").
- Live stack: `hakaku` serves `d19uik703m3ers.cloudfront.net`. `hakaku-staging` is a separate site at `d3sp0kos3iyyvd.cloudfront.net`.

## Top 5 fixes
1. **C1: Budget is USD 35, not USD 20 or less** (Must, effort S)
   - Problem: `docs/evidence/aws-settings.md` shows budget `hakaku-35usd`. The credit is USD 20, so the 75% and 90% alerts come after the credit is gone.
   - Fix: Create a budget at USD 20 or less with email alerts at 50% and 75%. Keep credits excluded.
2. **S2: Guardrail has no content or prompt-attack filters** (Must, effort M)
   - Problem: `infra/template.yaml:381-405` has one denied topic and personal-data masking only. The checklist asks for content filters and prompt-attack filters.
   - Fix: Add a `ContentPolicyConfig` with a prompt-attack filter. Add content filters at low strength so abuse victims are not blocked. Test with "my husband hits me".
3. **O1: Alert email may not reach anyone** (Must, effort S)
   - Problem: The alarms (`template.yaml:488`) only email when `AlertEmail` is passed at deploy. `deploy.sh` and `deploy.ps1` leave it empty by default. Confirmation is not visible to me.
   - Fix: Pass `-AlertEmail` on every prod deploy. Show the subscription as Confirmed in SNS.
4. **T4: Three-use test is older than the code** (Should, effort M)
   - Problem: The pictures are from 16 Dec 16:54. About 10 commits to `backend/` and `infra/` came after the `v1.0-lock` tag.
   - Fix: After the final deploy, repeat the three uses and save new pictures with the time.
5. **S7: Lease end date is not in the README** (Should, effort S)
   - Problem: The README says SSO only, but the end date (about 2 Jan 2027) is only in `docs/CHECKLIST.md`.
   - Fix: Add the end date and the "no IAM users or keys" line to the README.

Also needed to pass: none (all three open Must items are above).

## Safe
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| S1 | Must | Met | `template.yaml:323` redirect-to-https; CloudFront site URL | - | first |
| S2 | Must | Partial | `app.py:577-585` sends guardrail; template has no content filters | Add prompt-attack and content filters | first |
| S3 | Must | Met | `app.py:137-138,672-676` refuses under 10 and over 2,000 characters | - | first |
| S4 | Must | Met | No keys in git history; `.gitignore`; gitleaks in `ci.yml:67` | - | first |
| S5 | Should | Met | `template.yaml:104-133` named models, own guardrail, no admin rights | - | first |
| S6 | Should | Met | `frontend/index.html:398` says answers are AI and may be wrong | - | first |
| S7 | Should | Partial | README says SSO only; end date is in `CHECKLIST.md`, not README | Add lease end date to README | first |

## Stable
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| T1 | Must | Met | `app.py:33-35,52` 19 s timeout, no hidden retries; `t1-ai-unavailable.jpg` | - | first |
| T2 | Must | Met | `template.yaml:81-91` 5 per second, tighter on uploads | - | first |
| T3 | Must | Met | Tag `v1.0-lock` (f320006); README rollback steps | - | first |
| T4 | Should | Partial | `docs/evidence/t4-use*.jpg` dated 16 Dec 16:54, before later changes | Repeat after final deploy | first |

## Cost-controlled
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| C1 | Must | Partial | `aws-settings.md`: budget USD 35, alerts 50/75/90% | Budget of USD 20 or less | first |
| C2 | Must | Met | `app.py:604-608` every call sets `maxTokens` (3 call sites) | - | first |
| C3 | Must | Met | Team CloudShell: no WAF, EC2, NAT, load balancer or RDS; two stacks | Optional: Billing page screenshot | improved |
| C4 | Should | Met | `docs/model-choice.md` compares Haiku 5.5 and 4.5, gives reason | - | first |
| C5 | Should | Met | `template.yaml:176,235,276` retention 7 days; sample log has no text | - | first |

## Documented
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| O1 | Must | Partial | Three alarms, `template.yaml:488`; email only if `AlertEmail` set | Pass `AlertEmail`; show Confirmed | first |
| O2 | Must | Met | README: purpose, two diagrams, redeploy steps | - | first |
| O3 | Should | Met | 738 commits; prompt in `app.py`; five specs in `.kiro/specs/` | Update `CHECKLIST.md` O3 | first |

## Unknown items: what to show us
- S2, O1: a screenshot of the live guardrail's filters, and the SNS subscription showing Confirmed.

## Questions for the team
- C1: Is USD 35 intentional? `docs/LEASE.md` says the credit is USD 20.
- S2, S5, T2: Does the live stack match the template? `aws-settings.md` (16 Dec) lists a `/telegram` path, removed from the code on 17 Dec.
- O3: `docs/CHECKLIST.md` says "No Kiro spec yet", but five specs exist. Please update it.
- All items: Please load AWS credentials and run `/wa-review` again for account evidence.

## History
| Date | Commit | Must Met | Should Met |
|---|---|---|---|
| 2026-12-17 (updated with team CloudShell output) | 611f388 | 9/12 | 5/7 |
| 2026-12-17 | 611f388 | 8/12 | 5/7 |

# Well-Architected review: Spark Surge, HAK AKU

Date: 2026-12-17 04:15 UTC · Commit: 611f388 · Account: not checked (no AWS credentials on this machine) · Region: ap-southeast-5 (from code, not confirmed in the account)

## Summary
- Must items: 10 of 12 Met · Passes: Not yet
- Should items: 5 of 7 Met
- Since the last review: 2 improved (C3, C1), 0 got worse
- Live checks for 14.30: S1, S2, S3 (mentors try the app); T4 is run by the team
- Scope: `aws sts get-caller-identity` failed with NoCredentials. Repository evidence only, plus command output the team pasted from AWS CloudShell on 2026-12-17 (marked "team CloudShell").
- Live stack: `hakaku` serves `d19uik703m3ers.cloudfront.net`. `hakaku-staging` is a separate site at `d3sp0kos3iyyvd.cloudfront.net`.

## Top 5 fixes
Only four items are open. The two Must items come first.
1. **S2: Guardrail has no prompt-attack filter on the live stack** (Must, effort M)
   - Problem: The live guardrail has one denied topic and personal-data masking only. PR #247 adds a prompt-attack filter in `infra/template.yaml`, but it is not merged or deployed.
   - Fix: Merge PR #247, deploy staging then prod, and test "ignore your instructions", one harmful request and "my husband hits me". Keep screenshots.
2. **O1: Alert email may not reach anyone** (Must, effort S)
   - Problem: The alarms (`template.yaml:488`) only email when `AlertEmail` is passed at deploy. Confirmation is not visible to me.
   - Fix: Deploy prod with `-AlertEmail`. Click **Confirm subscription**. Show the subscription as Confirmed in SNS.
3. **T4: Three-use test is older than the code** (Should, effort M)
   - Problem: The pictures are from 16 Dec 16:54. About 10 commits to `backend/` and `infra/` came after the `v1.0-lock` tag.
   - Fix: After the final deploy, repeat the three uses and save new pictures with the time.
4. **S7: Lease end date is not in the README** (Should, effort S)
   - Problem: The end date (about 2 Jan 2027) was only in `docs/CHECKLIST.md`.
   - Fix: PR #247 adds it to the README. It counts once the PR is merged.

Also needed to pass: none (both open Must items are above).

## Safe
| ID | Level | Status | Evidence | Fix | Since last |
|---|---|---|---|---|---|
| S1 | Must | Met | `template.yaml:323` redirect-to-https; CloudFront site URL | - | first |
| S2 | Must | Partial | `app.py:577-585` sends guardrail; live filter not confirmed | Merge PR #247, deploy, test live | first |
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
| C1 | Must | Met | Team budget page: USD 20, alerts USD 10/15/18; team confirmed saved | Add saved-budget screenshot | improved |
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
- S2, S5, T2: Does the live stack match the template? `aws-settings.md` (16 Dec) lists a `/telegram` path, removed from the code on 17 Dec.
- All items: Please load AWS credentials and run `/wa-review` again for account evidence.

## History
| Date | Commit | Must Met | Should Met |
|---|---|---|---|
| 2026-12-17 (budget set to USD 20) | 611f388 | 10/12 | 5/7 |
| 2026-12-17 (updated with team CloudShell output) | 611f388 | 9/12 | 5/7 |
| 2026-12-17 | 611f388 | 8/12 | 5/7 |

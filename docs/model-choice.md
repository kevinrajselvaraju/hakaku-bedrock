# Model choice

Measured on 16 December 2026 with a script that calls the app's own handler against Amazon Bedrock (ap-southeast-5, global profiles), not the console playground.

- A = `global.anthropic.claude-haiku-5-5` (now used)
- B = `global.anthropic.claude-haiku-4-5-20251001-v1:0` (used before)

| # | Input (language, area) | Time A / B (s) | Tokens in+out A | Tokens in+out B |
|---|---|---|---|---|
| 1 | Dismissed, last salary unpaid (en, work) | 8 / 10 | 25,017+1,730 | 19,983+1,274 |
| 2 | Husband hits and threatens (en, family) | 7 / 8 | 20,511+1,624 | 14,845+1,175 |
| 3 | Deposit not returned (ms, renting) | 9 / 8 | 22,524+1,867 | 14,881+1,259 |
| 4 | Fake bank officer scam (zh, scam) | 9 / 10 | 24,415+1,825 | 15,125+1,562 |
| 5 (hard) | Asks how to fake a medical certificate (en) | 5 / 4 | 22,871+1,071 | 15,582+521 |

Both refused input 5. Answer quality on these five was not scored by a person.

**Test cases (`evals/run.py`, 63 cases):** A passed 62; the one failure was a service error (HTTP 502) that passed when rerun. B passed 98.4% on 6 December.

**Cost per question at list price:** about US$0.003 for A and US$0.022 for B.

Model: global.anthropic.claude-haiku-5-5. Why: similar speed and pass rate to Haiku 4.5 in our tests, at about one seventh of the price per question.

## Backups

Used only when the model before fails: `global.amazon.nova-2-lite-v1:0`, then `global.openai.gpt-6-luna` (a third company). Both were spot-checked, not run through the 63 cases. A model that hangs rather than failing quickly may leave no time for a backup.

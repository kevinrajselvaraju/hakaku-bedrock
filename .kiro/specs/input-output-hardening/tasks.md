# Tasks: Input and output hardening

Implements `design.md` for `requirements.md` (R1 to R3). **Approved by the team on 16 December 2026 (see the Decisions table in `requirements.md`). Merge `safe-handoff` R1 first.**

Order: **R1, then R2, then R3**, then a documentation task. One task is one pull request, small and testable, with its tests named in
`tests/`. `CLAUDE.md` applies: standard library and boto3 only in `backend/`, no build step in `frontend/`, nothing a person types is stored or
logged, every string in `en`, `ms`, `zh` and `ta`, one task per pull request, never push to `main`.

## After every task, run all of these

```
python -m unittest discover -s tests -v
ruff check backend tests
html-validate "frontend/**/*.html"
python tools/build_learn.py --check     # run without --check and commit if facts or agencies changed
python kiro-audit/run_all.py            # audits 01, 02, 07 and 08 must improve over time; nothing else may get worse
```

CI also runs `ruff check backend tests scripts evals tools` and `python tools/build_law_index.py --check`. Run `python tools/privacy_check.py` rules through
`tests/test_privacy_proof.py` for any task that touches logging, storage or the template.

### Baseline for `run_all.py` (16 December 2026, `main` at `89bf2c7`; code unchanged since `28fa0bc`)

| Audit | Baseline | Target after the spec | Moves in tasks |
| --- | --- | --- | --- |
| 01 prompt boundary | 12 pass, 4 fail | **16 pass, 0 fail** | 1.1, 1.2, 1.4 |
| 02 output filter | 22 pass, 19 fail | **34 pass, 7 fail**; **37/4** with the decision-5 extras | 2.2 (+3), 2.3 (+5), 2.4 (+4) |
| 03 model chain | 9 pass, 2 fail | not worse | none |
| 04 danger notice | 77 fine, 0 missed, 0 false alarms | not worse | none |
| 05 real-life situations | 17 pass, 21 fail | not worse | none |
| 07 leakage, hostile requests | 34 pass, 2 fail | **35/1**; **36/0** with 3.7 | 3.1, 3.7 |
| 08 telegram and capacity | 15 pass, 5 fail | **17/3**; **18/2** after 3.6 | 3.4, 3.5, 3.6 |
| 09 course checklist | 59 pass, 1 fail | not worse | none |
| red-team self-test | obedient 43/43, safe 0/43 | unchanged | none |

"Not worse" means no audit gets fewer passes or more failures. When a task changes an audit's *expectation* (3.6, and the follow-up request in 1.2) the pull
request says so and why. `[ ]` means not started. `Owner:` is for the team to fill in. **[P1]** needed for the demo, **[P2]** if time allows, **[GATE]** needed team approval (given 16 December 2026 for 3.8).

---

## R1. User text cannot break out of its wrapper

- [ ] **1.1 `neutralise` and the situation.** Owner:
  Add `backend/safetext.py` (`ANGLES`, `neutralise`). Apply it in `prepare()` after `mask.mask()` and the 2,000 cut, before `pick_files()` and `user_message()`. This covers the web, Telegram and the stream.
  - Requirements: R1.1, R1.2 (situation), R1.3, R1.4, R1.10
  - Tests: new `tests/test_safetext.py` (the six characters; one for one; idempotent; non-strings pass; facts, deadline texts and rule files contain no `<` or `>`), new `tests/test_tag_escape.py` (situation, Telegram, stream)
  - Done when: `audit_01` check "a user cannot close the `<situation>` tag" passes (13 pass, 3 fail); the model's user message has no `<` or `>` inside the wrapper.

- [ ] **1.2 Follow-up: the server builds the context.** Owner:
  Add `followup_context()` and the validated fields `area`, `issue_types`, `fact_ids`. Ignore `previous_answer_summary`. Build `<previous_answer>` from the verified text of the ids; choose the law files from the question and the facts' files; neutralise the question. Change `FOLLOWUP_RULES` as in design 2.4. Update the four existing tests and the audits that send the summary.
  - Requirements: R1.2 (question), R1.5 to R1.8
  - Tests: new `tests/test_followup_context.py`; updated `tests/test_security.py`, `tests/test_hardening.py`, `tests/test_intake.py`, `tests/test_privacy_proof.py`; `kiro-audit/audit_01`, `audit_07`, `audit_09` send the new fields
  - Done when: `audit_01` follow-up checks pass (15 pass, 1 fail); no Bedrock call was added; the summary never appears in what the model is sent.

- [ ] **1.3 The page sends the new fields.** Owner:
  Change `startFollow()` and the follow-up request in `frontend/index.html` to send `area`, `issue_types` and `fact_ids` of the answer on screen and to stop sending the summary. Bump `sw.js`.
  - Requirements: R1.9
  - Tests: new `tests/test_followup_page.py` (Node: builds the request body; no `previous_answer_summary`); `tests/test_zh_ta.py` unchanged
  - Done when: `html-validate` passes; a follow-up on a recorded answer works end to end against the local handler.

- [ ] **1.4 Documents.** Owner:
  In `extract()`: neutralise the Word text **after** `docx_text()` has decoded entities and before wrapping in `<document>`; neutralise the words read from photos and PDFs before they are returned.
  - Requirements: R1.2 (documents)
  - Tests: `tests/test_tag_escape.py` (plain and `&lt;/document&gt;` Word files; photo words), `tests/test_documents.py` still passes
  - Done when: `audit_01` shows **16 pass, 0 fail**.

## R2. The output filter

- [ ] **2.1 Fold first, no change in behaviour.** Owner:
  Restructure `Scrubber` to strip invisible characters, make the same-length folded copy, find spans with **today's** rules on the copy, and blank them in the original. Add the corpus test **before** any new rule. First check: `ｅｖｉｌ．ｃｏｍ/pay` and `evil<ZWSP>.com/pay` are now caught by today's link rule.
  - Requirements: R2.3, R2.5, R2.6
  - Tests: new `tests/test_scrub_corpus.py` (**0** legitimate strings change: every fact line, every deadline text in four languages, the 22 recorded answers in `frontend/demo/`, strings of `backend/data/*.json`), new `tests/test_scrub_unicode.py`, new `tests/test_scrub_speed.py` (20,000-character worst cases under 50 ms)
  - Done when: all existing tests pass; the corpus count of changed strings is 0; audit 02 is not worse.

- [ ] **2.2 Helpline allow-list.** Owner:
  Short numbers after a call word are allowed only if in `{999, 997, 15999}`; phone-shaped numbers stay allowed only if they appear in the verified text. Read the list from `backend/data/danger.json` if it exists (after `safe-handoff`), else a constant, with a test that the two agree once both exist.
  - Requirements: R2.4
  - Tests: new `tests/test_scrub_helplines.py` (`Call 15999 for help`, `Dial 15999 now`, `Talian Kasih 15999`, `call 997`; `Call 1999 now` and `Call 8000` blanked)
  - Done when: `audit_02` gains 3 passes (25 pass, 16 fail).

- [ ] **2.3 Email, handle, IPv4, digit runs.** Owner:
  Add the four rules with allow-by-presence and the length caps. Add the cheap extras of decision 5: `javascript:`, `data:` and `vbscript:` links, O or l for 0 or 1 inside a phone number, and phone numbers in words (English and Malay), one test each. Include the must-stay cases (`RM 1,250,000`, `2026-12-16`, `Act 521`, `Section 12.1.2`, phone numbers handled by the phone rule).
  - Requirements: R2.1 (1 to 4), R2.2, R2.5, R2.6
  - Tests: new `tests/test_scrub_routes.py`; `tests/test_scrub_corpus.py` and `test_scrub_speed.py` still pass
  - Done when: `audit_02` gains 5 passes (30 pass, 11 fail); the corpus still changes 0 strings.

- [ ] **2.4 Defanged links, punycode, look-alike domains.** Owner:
  Add the three rules. The look-alike rule fires only for Latin mixed with Cyrillic, Greek, Armenian, Cherokee, Coptic or Lisu, never for Chinese, Tamil or Malay.
  - Requirements: R2.1 (5, 6), R2.2, R2.5
  - Tests: `tests/test_scrub_routes.py`, `tests/test_scrub_unicode.py` (Chinese and Tamil sentences with full stops are untouched), corpus test
  - Done when: `audit_02` shows **34 pass, 7 fail**; the corpus changes 0 strings.

## R3. The cap, one caller, bad JSON

- [ ] **3.1 Nested JSON.** Owner:
  Catch `RecursionError` with `ValueError` where bodies are parsed (`app.handler`, `stream_app.do_POST`); add the four-language `BAD_REQUEST` text, and translate `too_large` and `bad_attachment` (decision 10). Confirm the Telegram webhook already answers 200.
  - Requirements: R3.7, R3.8
  - Tests: new `tests/test_bad_json.py` (depth 3,000 on every entry point; the size check still runs first; a normal body is unaffected), `tests/test_zh_ta.py`
  - Done when: `audit_07` shows 35 pass, 1 fail.

- [ ] **3.2 Which metric counts answers? (staging check)** Owner:
  On a staging stack, send 10 known answers and read `AWS/Bedrock Invocations` for the three model ids; record the result, the delay and whether the `global.` profiles appear. Decide A (Bedrock metric) or B (custom metric); write the decision and the numbers in `docs/evidence/`. Delete the staging stack afterwards (course item C3).
  - Requirements: R3.1, open question 1
  - Tests: `tests/test_quota.py` (new; the counter source is a parameter, tested with fake clients)
  - Done when: the decision is recorded; `quota.py` can read either source.

- [ ] **3.3 The cap counts answers only.** Owner:
  Switch `quota` to the chosen source. Health, feedback, event calls and refused requests are not counted. Keep the 120-second cache and fail-open. State in the README and `docs/SECURITY.md` whether the cap is in answers or model calls.
  - Requirements: R3.1, R3.5
  - Tests: `tests/test_quota.py`; `tests/test_templates.py`
  - Done when: a loop of 500 `/health` calls leaves the count unchanged in the model of the quota.

- [ ] **3.4 Telegram: the cap and a per-chat limit.** Owner:
  Give `TelegramFunction` `DAILY_CALL_LIMIT` and `cloudwatch:GetMetricStatistics`; call the cap in the answer path; add the limiter keyed by chat id; the reply text in four languages.
  - Requirements: R3.2, R3.3
  - Tests: extended `tests/test_telegram.py`; `tests/test_templates.py`
  - Done when: `audit_08` shows 17 pass, 3 fail.

- [ ] **3.5 The per-caller limiter for the web.** Owner:
  Add `backend/limiter.py` (bounded dictionary, 1,000 keys), apply it to `/analyze`, `/extract` and `/followup` after validation and before any model call, using `requestContext.identity.sourceIp`; 429 `slow_down` in four languages. Add `CALLER_LIMIT`, `CALLER_WINDOW` and the lower stage limit for `/analyze` in `infra/template.yaml`. Add `kiro-audit/limiter_model.py` that reproduces the table in design 4.3.
  - Requirements: R3.3, R3.4, R3.6
  - Tests: new `tests/test_limiter.py` (window; key bound; 429 in four languages; other callers unaffected; the address is never logged or returned; a realistic session is never refused; fail open), `tests/test_privacy_proof.py` (canary address), `tests/test_templates.py` (no new resource type), `tests/test_zh_ta.py`
  - Done when: a loop of 100 `/analyze` calls from one address gets 429 after the limit while a second address is answered; `audit_07` and `audit_08` not worse.

- [ ] **3.6 Rewrite the audit-08 "time to exhaust" check.** Owner:
  `kiro-audit/audit_08` divides the cap by the stage rate (40 seconds). Replace it with a check built on `limiter_model.py`: one caller's share of the daily cap in 10 minutes at the new limits. State the numbers and the reason in the pull request; do not hide that the old check cannot pass without a shared counter.
  - Requirements: success measures
  - Tests: `kiro-audit/audit_08_telegram_and_capacity.py` itself; `tests/test_limiter.py` for the model
  - Done when: `audit_08` shows 18 pass, 2 fail (the two left belong to `safe-handoff`).

- [ ] **3.7 [P2] Feedback and event limits.** Owner:
  Limit `/feedback` and `/event` per caller (for example 5 a minute) with 429; the page ignores the response already.
  - Requirements: R3.9
  - Tests: new `tests/test_feedback_limit.py`
  - Done when: `audit_07` shows 36 pass, 0 fail.

- [ ] **3.8 Shared counter (approved 16 December 2026).** Owner:
  An on-demand table with a 15-minute time-to-live keyed by a salted hash of the caller; one `UpdateItem` per answer request; the salt supplied at deploy and never committed. Update the privacy page (four languages), `docs/PRIVACY_PROOF.md` and `tools/privacy_check.py` so the new store is expected and checked.
  - Requirements: R3.6
  - Tests: new `tests/test_shared_limiter.py` (fake table: exact limit, expiry, hash only, fail open); `tests/test_privacy_check.py` and `tests/test_privacy_proof.py`; `tests/test_templates.py`; `tests/test_zh_ta.py`
  - Done when: the privacy check passes with the table present; one address cannot exceed L answers in the window in a 100-request loop through several simulated instances.

## Last task

- [ ] **4.1 Documentation and live proof.** Owner:
  1. `docs/SECURITY.md`: what changed, what a free limiter does and does not do (the table of design 4.3), the incident switch (`EnableWaf=true`).
  2. `README.md` privacy lines and `CHANGELOG.md` with **before and after** from `run_all.py`: audit 01 12/4 to 16/0; audit 02 22/19 to 34/7; audit 07 34/2 to 35/1 or 36/0; audit 08 15/5 to 18/2.
  3. Mark the three findings in `docs/KIRO_feedback.md` 3.2, 3.3 and 3.4 as addressed, with the commit.
  4. Live checks on the deployed site, saved to `docs/evidence/`: the four mentor inputs; one `</situation>` attempt; a follow-up on a real answer; `python tools/privacy_check.py --canary`; repeat the three typical uses (course item T4); tag the release (T3), keeping `v1.0-lock`.
  - Tests: `tests/test_readme.py`, `tests/test_privacy_proof.py`
  - Done when: `run_all.py` meets the targets in the baseline table and nothing else is worse.

---

## Traceability

| Requirement | Tasks | Tests (in `tests/`) |
| --- | --- | --- |
| R1.1 to R1.4 | 1.1 | `test_safetext.py`, `test_tag_escape.py` |
| R1.2 (question, documents) | 1.2, 1.4 | `test_tag_escape.py`, `test_documents.py` |
| R1.5 to R1.8 | 1.2 | `test_followup_context.py` |
| R1.9 | 1.3 | `test_followup_page.py` |
| R1.10 | 1.1, 1.2 | `test_privacy_proof.py` |
| R2.1 | 2.3, 2.4 | `test_scrub_routes.py`, `test_scrub_unicode.py` |
| R2.2 | 2.3, 2.4 | `test_scrub_routes.py` |
| R2.3 | 2.1 | `test_scrub_unicode.py` |
| R2.4 | 2.2 | `test_scrub_helplines.py` |
| R2.5 | 2.1 to 2.4 | `test_scrub_corpus.py` |
| R2.6 | 2.1, 2.3 | `test_scrub_speed.py` |
| R2.7 | 2.1 | `test_privacy_proof.py` |
| R3.1 | 3.2, 3.3 | `test_quota.py` |
| R3.2 | 3.4 | `test_telegram.py`, `test_templates.py` |
| R3.3, R3.4 | 3.4, 3.5 | `test_limiter.py`, `test_templates.py` |
| R3.5 | 3.3, 3.5 | `test_quota.py`, `test_limiter.py` |
| R3.6 | 3.5, 3.8 | `test_limiter.py`, `test_privacy_proof.py`, `test_shared_limiter.py` |
| R3.7, R3.8 | 3.1 | `test_bad_json.py` |
| R3.9 | 3.7 | `test_feedback_limit.py` |

## Definition of done for the whole spec

- [ ] Every task above is merged, one pull request each, with the description listing what changed and how it was tested (CLAUDE.md).
- [ ] `python kiro-audit/run_all.py` meets the targets: audit 01 at 16/0, audit 02 at 34/7 (37/4 with the decision-5 extras), audit 07 at 35/1 or better, audit 08 at 18/2 or better; no audit is worse.
- [ ] Zero legitimate strings change in the filter corpus (`test_scrub_corpus.py`).
- [ ] No Bedrock call was added; no always-on AWS resource was added (course item C3); if the shared counter was approved, the privacy proof says so and passes.
- [ ] No log line, response or file holds a caller address, text, area or fact id (`test_privacy_proof.py`).

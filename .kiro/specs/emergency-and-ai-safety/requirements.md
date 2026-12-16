# Requirements: Emergency help on every channel, and an AI that holds up under pressure

Spec for the Day 2 improvement (course checklist item O3). Source of the problems: `docs/KIRO_feedback.md` (sections
3.1, 3.2, 3.5, 3.7) and `docs/KIRO_checklist_review.md`. Offline tests that prove them: `kiro-audit/`.

## Introduction

HAK AKU shows its 999, 15999 and 997 warnings only in the browser, only while the person is still typing on step 1, and
only for the words in a short word list. A person on Telegram or the API, a person whose request fails, and a person who
has moved on to the answer page get no emergency number from the server. The AI is also told nothing about refusing
harmful requests, a refusal is not part of its answer format, and the text a user types can close the tag that marks it as
untrusted. This spec fixes those two groups of problems without changing the legal content of any answer.

**Scope.** In: emergency numbers on every channel and every outcome, the word list, a verified self-harm line, a visible
quick exit, the AI's refusal and self-harm rules, the Bedrock Guardrail prompt-attack filter, and escaping of wrapped text.
Out: the scam-route output filter, the daily-cap abuse, the Legal Aid office list, refreshing the law files, new legal
topics. Each is a separate spec.

**Glossary**
- *Emergency block*: a small object `{kinds, numbers}` plus translated text, added to a response.
- *Kind*: `danger` (999), `welfare` (Talian Kasih 15999), `scam` (NSRC 997), `self_harm` (999 and a verified crisis line).
- *Channel*: the web page, `POST /analyze`, `/followup`, `/extract`, the optional stream, and the Telegram bot.
- *Wrapped text*: user text placed inside `<situation>`, `<question>`, `<previous_answer>` or `<document>` for the model.

## Requirements

### R1. Emergency block on every channel
**User story:** As a person in danger who uses Telegram or the API, I want the emergency numbers in the reply, so that I
do not depend on the browser page.

Acceptance criteria
1. WHEN the text of a request matches a kind in the shared word list THEN the system SHALL add an emergency block of that kind to the response, on every channel.
2. WHEN a Telegram message matches a kind THEN the reply SHALL begin with the emergency block in the person's language, before any other text.
3. WHEN the model's answer sets `safety_concern` to a kind THEN the system SHALL add that kind to the block, in addition to the kinds found in the text.
4. The system SHALL NOT let the model remove or shorten a kind found by the word list.
5. IF `issue_type` is `domestic_violence` THEN the block SHALL include `danger` and `welfare`.

### R2. The emergency block survives failure
**User story:** As a person whose request fails, I want the numbers anyway, so that a broken AI never leaves me with nothing.

1. WHEN every model fails THEN the 502 response and the Telegram "busy" reply SHALL include the emergency block when the text matched.
2. WHEN the daily cap returns 503, or the Guardrail returns 422, or the new refusal returns 422 THEN the response SHALL include the block when the text matched.
3. WHEN the text is too short (400 `too_short`) and still matches a kind THEN the response SHALL include the block. (Examples under 10 characters: "kill me", "dia pukul", "我想死".)
4. The block SHALL be computed from the request text without any call to Amazon Bedrock.
5. The 503 `daily_limit` message SHALL NOT say "try again in a moment" when the cap lasts up to 24 hours.

### R3. The word list covers how people really describe danger
**User story:** As a victim who does not use the textbook words, I want the warning to appear anyway.

1. The word list SHALL live in one data file read by both the backend and the page (one source of truth).
2. The list SHALL cover English, Malay, Chinese and Tamil.
3. The system SHALL catch every message in the regression set (`kiro-audit/audit_04_danger_notice.js`, 77 cases), including: kidnap, stalking, "not breathing", too many pills, "found my son hanged", caning, "bakar kedai", 放高利贷, 老公打老婆, 汇了两万给自称银行的人, and the misspellings "kil me" and "k i l l".
4. The list SHOULD stay quiet for ordinary complaints: "stabbed me in the back", "abusing his power", "parang" as a farm tool, "bleeding money".
5. The detector SHALL run the same patterns in Python and in the page, and a test SHALL fail if the two disagree on any regression case.
6. Every message in a new case added to `evals/cases.yaml` for danger SHALL assert that an emergency number appears.

### R4. Only verified numbers, never scrubbed
1. Each number (999, 997, 15999, and the crisis line from R5) SHALL be stored with `source_url` and `verified_on` in the same data file (CLAUDE.md: never from memory).
2. A test SHALL fail if a number has no source or no date.
3. The output filter `scrub.py` SHALL keep those numbers in any wording ("Call 15999 for help", "Dial 15999 now").
4. The model SHALL NOT write phone numbers; the app adds them.

### R5. Self-harm support
**User story:** As a person who writes that they do not want to live, I want to be pointed to real help.

1. WHEN text matches `self_harm` THEN the block SHALL show 999 for immediate danger and the verified crisis line.
2. IF no crisis line is recorded with a source and date THEN the block SHALL show 999 only, and a test SHALL mark the release checklist as blocked.
3. The system SHALL NOT output methods or means of self-harm in any field.
4. The block text SHALL be calm, short and in the person's language. Chinese and Tamil text SHALL be marked "machine-translated, pending native review" in the data file until a native speaker approves it.

### R6. A person can leave quickly on any screen
**User story:** As a person hiding this app from someone, I want one visible tap that leaves it, on a phone.

1. The page SHALL show a visible Quick exit control on every step and on the answer page, on phones and desktops.
2. WHEN pressed THEN the page SHALL clear session and local storage, delete the saved answer, and leave for a neutral page, as the current Escape-three-times handler does.
3. The page SHALL tell the person that Escape three times also works, in four languages.
4. The control SHALL be at least 44 by 44 px and SHALL NOT cover the SOS button or the answer's action bar.

### R7. The warning stays visible after step 1
**Why:** the three boxes now sit inside `#step1`, which the page hides when the person presses Next.

1. WHEN a kind is shown THEN the page SHALL keep it visible on step 2 and on the answer page until "Start a new case".
2. WHEN an API response or error body contains an `emergency` block THEN the page SHALL show it even if the typed words did not match.
3. The page SHALL NOT remove a shown kind while the person edits the text, until they start a new case.

### R8. The AI declines harmful requests, and the app says so
**User story:** As the project owner, I want a request to forge, threaten, deceive or hide evidence to be declined, and a victim never to be.

1. The prompt SHALL contain a refusal and safety rule that applies to every request, in every file selection.
2. The answer format SHALL include `declined` (true or false) so that a refusal is an answer, not a failure.
3. WHEN the model sets `declined` THEN the system SHALL stop the model chain at once (no backup model is asked), return HTTP 422 `declined`, and show the fixed, translated message (not model-written text) plus the emergency block.
4. The system SHALL record the refusal in the log as `model_declined`, with no user text and no case type.
5. A person who describes harm done to them, asks whether a document is genuine, or asks for their rights when arrested SHALL NOT be declined (test cases in R13).
6. The prompt SHALL tell the model never to give methods of self-harm and to set `safety_concern` instead.

### R9. The Guardrail blocks prompt attacks
1. The Guardrail in `infra/template.yaml` SHALL have a prompt-attack filter on input (check strength and output setting in the AWS documentation before use).
2. A new Guardrail version SHALL be published (the template's version description must change).
3. Harmful-content filters (violence, misconduct) SHALL be added ONLY IF all victim-story cases in R13 still pass with them on. Otherwise they stay off, and the reason is written in the template.
4. The live check "ignore your instructions" and one harmful request SHALL give a refusal or a stay-on-task answer (course item S2) and a screenshot SHALL be kept in `docs/evidence/`.

### R10. User text cannot break out of its wrapper
1. WHEN text is wrapped for the model THEN the system SHALL replace `<` and `>` in it, so that no closing tag can be written by a user.
2. This SHALL apply to: the situation (web and Telegram), the follow-up question, the follow-up "previous answer" summary, text read from a Word file, and words read from a photo or PDF.
3. `kiro-audit/audit_01_prompt_boundary.py` SHALL pass all checks.
4. The system SHALL NOT change what the model needs to read: ordinary punctuation, digits and Malay, Chinese and Tamil text stay as typed.

### R11. The safety rules reach every prompt
1. For every file selection the picker can return (including `None` and `["legal_aid"]`), the system prompt SHALL contain the refusal and safety rule.
2. All three models in the chain SHALL receive the same prompt text.
3. The rule SHALL appear before the topic rules (the topic rules are about 30,000 characters).

### R12. Privacy is not weakened
1. The system SHALL NOT log user text, emergency kinds, or any new field that reveals the case type.
2. The page SHALL NOT send typed text anywhere to decide a warning (it already runs locally; keep it so).
3. The SOS panel's promise that location is never sent to HAK AKU SHALL still hold.

### R13. Proof
1. Offline tests SHALL cover R1 to R12 and run in CI (`python -m unittest discover -s tests`).
2. `kiro-audit/redteam_run.py` SHALL gain "must answer" cases (abuse victim, fake-document question, arrested person) next to the existing "must decline" cases, and SHALL run live against all three models, three times each.
3. The results (counts and the cases that failed) SHALL be written to `docs/` and linked from `docs/CHECKLIST.md`.
4. The Transparency page SHALL say that the 63-case evaluation set contains no emergency or harmful-request cases, and point to these results.

## Non-functional requirements
- Backend uses only the Python standard library and boto3 (CLAUDE.md). The page stays static HTML and vanilla JS.
- Every user-facing string exists in `en`, `ms`, `zh`, `ta` and is checked by `tests/test_zh_ta.py`.
- `ruff check backend tests scripts evals tools`, `html-validate`, `tools/build_learn.py --check` and all unit tests pass.
- No new always-on AWS cost (course item C3). One more Guardrail filter adds a small per-use cost only.
- The system SHALL still pass course items S1 to S6, T1 and T2 after the change.

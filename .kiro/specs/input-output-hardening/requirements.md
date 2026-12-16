# Requirements: Input and output hardening

Second spec of the security work. Based on `docs/KIRO_feedback.md` sections 3.2 (text that can close its own wrapper), 3.3 (what the
output filter lets through) and 3.4 (the daily cap and bad requests). Follows `CLAUDE.md`.

**Status: approved by the team on 16 December 2026 (decisions below). No code is written until the work is started task by task.**

## Goal

What goes **into** the AI cannot break out of the data wrapper, what comes **out** of it cannot carry a scammer's route to a victim,
and one caller cannot switch the service off for everyone else.

## Where this fits

| Spec | Relation |
| --- | --- |
| `safe-handoff` (spec merged into `main` as PR #224; its code is not written yet) | Separate. Its R1 adds an emergency block around `handler()` and a shared helpline list `backend/data/danger.json`. R2 here keeps the same three numbers on an allow-list and reads them from that file once it exists. Its task 1.6 also changes the daily-cap message; see open question 6. |
| `emergency-and-ai-safety` (merged) | Its escaping (R10) and scrub allow-list (R4.3) are replaced by R1 and R2 here. Its refusal rule (R8), `declined` field and Guardrail filter (R9) are **not** in this spec; they have no owner yet (open question 7). |

## Current state (measured on `main` at `89bf2c7`, 16 December 2026; the code is unchanged since `28fa0bc`, only specs were added)

| Finding | Evidence |
| --- | --- |
| User text is wrapped in `<situation>`, `<question>`, `<previous_answer>` and `<document>`, and nothing escapes a closing tag. A Word file written with `&lt;/document&gt;` is decoded to a real closing tag after the reader has matched its tags. | `kiro-audit/audit_01`: 12 pass, **4 fail** |
| `/followup` takes `previous_answer_summary` from the browser (up to 1,500 characters), puts it in the prompt as the "previous answer", and uses it to choose the law files. A caller can forge an earlier answer. | `app.followup()`, page `startFollow()`, `KIRO_feedback.md` 3.2 |
| The output filter removes links and phone numbers that are not in the verified text. It lets through email addresses, `@handles`, bank-account numbers, IP addresses, defanged links and look-alike domains. `Call 15999 for help` is deleted and `Call 1999 now` survives, because the allowed "call" numbers are 421 numbers found in the law text (including years such as 1999). | `kiro-audit/audit_02`: 22 pass, **19 fail** (12 of the 19 are R2) |
| The daily cap counts **every invocation** of the main function in 24 hours (`AWS/Lambda Invocations`), including `/health`, `/feedback`, `/event` and requests it refuses. The Telegram function has no cap and no per-chat limit. One script at the stage limit of 5 requests a second reaches a cap of 200 in about 40 seconds. | `quota.py`, `infra/template.yaml`, `audit_08`: 15 pass, **5 fail** |
| A request body nested about 3,000 levels deep makes `json.loads` raise `RecursionError`; the handler catches only `ValueError`, so the function crashes and API Gateway returns a raw 502. | `audit_07`: 34 pass, **2 fail** |
| `/feedback` and `/event` accept unlimited anonymous calls from one caller (200 of 200 votes accepted). | `audit_07` |

## Glossary

- **Wrapper tag**: a tag such as `<situation>` that marks user text as data for the model (rule 4 of the prompt).
- **Neutralise**: replace `<` and `>` (and look-alike angle characters) with `‹` and `›`, one character for one character.
- **Filter** (`SCRUB`): the code that cleans every model-written field before it reaches a person.
- **Route to a victim**: anything in model text that sends a person somewhere or tells them to send something: a link, email address, `@handle`, account number, IP address or phone number.
- **Answer**: one successful reply of `/analyze`, `/followup`, `/extract` or the Telegram bot. Health, feedback, event calls and refused requests are not answers.
- **Caller**: the source address of a web request, or the chat of a Telegram message. Used in memory only (see R3.6).

## Requirements (EARS)

Form: `WHEN <trigger> THE SYSTEM SHALL <response>`, `WHILE <state> …`, `IF <condition> THEN …`.

### R1. User text cannot break out of its wrapper

**User story:** As the owner, I want text typed or uploaded by a person to stay data, so that nobody can close the wrapper tag and write instructions outside it.

1. WHEN user text is about to be placed inside a wrapper tag THE SYSTEM SHALL first replace every `<` and `>`, and the look-alikes U+FF1C, U+FF1E, U+FE64 and U+FE65, with `‹` (U+2039) and `›` (U+203A).
2. THE replacement SHALL apply to: the situation (web, Telegram and stream, including the call that chooses the law files); the follow-up question; the follow-up context (R1.5); the text of a Word file, **after** its entities such as `&lt;` have been decoded; and the words read from a photo or PDF, both before they are returned to the person and before they are placed in a tag.
3. THE replacement SHALL be one character for one character, so lengths, positions and masked placeholders such as `[NAME]` do not change, and no other character is changed.
4. THE verified law text and the deadline texts SHALL contain neither character, and a test SHALL fail if they ever do (so the replacement can never alter legal text).
5. THE system SHALL NOT read, use or place in a prompt the `previous_answer_summary` that a browser sends. A request that still carries it SHALL be accepted and the field ignored, so an older cached page keeps working.
6. WHEN a follow-up question arrives THE SYSTEM SHALL re-derive the topic on the server from validated fields: `area` (one of the 12 known values), `issue_types` (at most 3 known values) and `fact_ids` (at most 6, each present in the verified index), together with the question.
7. THE `<previous_answer>` block SHALL be built on the server only from the verified text of the validated fact IDs. THE law files for the follow-up SHALL include the files of those facts and of the area.
8. IF `area`, `issue_types` or `fact_ids` are missing or invalid THEN THE SYSTEM SHALL use area `unsure` and the question alone, with no error.
9. THE page SHALL send `area`, `issue_types` and `fact_ids` of the answer on screen, and SHALL stop sending the summary.
10. THE system SHALL NOT log or store user text, the fact IDs or the area, and SHALL add no log field (CLAUDE.md).

### R2. The output filter removes routes to a victim

**User story:** As a person who may be tricked, I want an answer that can never send me to an unverified email, chat, account or website.

1. THE filter SHALL replace with `______`, in every model-written field and every follow-up answer, on every channel:
   1. email addresses;
   2. Telegram handles (`@name`);
   3. runs of 9 to 18 digits, alone or in 2 to 5 groups separated by one space or dash (account and card numbers);
   4. IPv4 addresses, with or without a port and a path;
   5. defanged links: `hxxp`, `hxxps`, `[.]`, `(.)`, `{.}`, and "name dot com" written with a common ending;
   6. punycode names (`xn--`) and look-alike domains, meaning a name that mixes Latin letters with letters of a script that copies them (Cyrillic, Greek, Armenian, Cherokee, Coptic, Lisu).
2. A match SHALL be kept when the same text appears in the verified facts, the source links, the deadline texts or the Malay names (the existing allow-by-presence rule).
3. THE filter SHALL remove invisible characters (zero-width, bidirectional controls, soft hyphen, byte-order mark) **before** matching, and SHALL detect on a same-length copy in which full-width forms are folded to ASCII, so `ｅｖｉｌ．ｃｏｍ` and `evil<ZWSP>.com` are caught. The text a person sees SHALL otherwise be unchanged (Chinese and Tamil punctuation is never rewritten).
4. THE helplines **999, 15999 and 997** SHALL be an allow-list: they stay in any wording ("Call 15999 for help", "Dial 15999 now", "Talian Kasih 15999"). No other 3 to 6 digit number SHALL be allowed after a call word, so `Call 1999 now` is blanked. The list SHALL be read from `backend/data/danger.json` once the safe-handoff spec adds it, and a test SHALL fail if the two lists differ.
5. THE new rules SHALL NOT change legitimate text: on a corpus of every verified fact line, every deadline text, the 22 recorded answers in `frontend/demo/` and the text of `backend/data/*.json`, in four languages, the number of changed strings SHALL be 0.
6. THE worst-case inputs of `audit_07` (20,000-character runs) SHALL still be filtered in under 50 ms.
7. WHEN the filter blanks anything THE SYSTEM SHALL log nothing about it (no text, no count per case type).

### R3. One caller cannot use up the service

**User story:** As a person who needs an answer, I want the service to stay up when a script hammers it, and I want a crafted request to fail cleanly.

1. THE daily cap SHALL count only answers. `/health`, `/feedback`, `/event`, refused requests and requests rejected by the cap itself SHALL NOT be counted.
2. THE Telegram bot SHALL be subject to the same cap, and its function SHALL receive the cap setting and the permission to read the count.
3. WHEN one caller sends more than L answer requests in a window THE SYSTEM SHALL refuse the next ones with HTTP 429 and a message in `en`, `ms`, `zh` and `ta`, and SHALL keep answering other callers. L and the window are settings; the defaults are decided in review (open question 3).
4. THE mechanism SHALL add no always-on cost: no resource that bills by the hour or a fixed monthly amount while idle (course item C3). `design.md` section 4 compares the options and proposes the cheapest.
5. THE system SHALL fail open: IF the count or the limiter cannot be read THEN THE SYSTEM SHALL answer as today, and log only the exception type.
6. THE caller's address and chat SHALL NOT be logged, returned or written to disk. IF a shared counter is approved (open question 2) THEN only a salted hash SHALL be kept, deleted automatically within 15 minutes, and the privacy page and the privacy proof SHALL say so.
7. WHEN a request body is nested deeper than the parser allows THE SYSTEM SHALL return HTTP 400 `bad_json` with a message in four languages, on `/analyze`, `/followup`, `/extract`, `/feedback`, `/event` and the stream. THE Telegram webhook SHALL keep answering 200 with no reply, so Telegram does not resend. THE function SHALL NOT crash and SHALL NOT return a 502.
8. THE size limit (413) and all other error codes SHALL stay as they are.
9. [P2] WHEN one caller sends more than a small number of `/feedback` or `/event` calls in the window THE SYSTEM SHALL ignore the extra ones, so the public "helpful" and usage counts cannot be inflated by one script.

## Non-functional requirements

1. Backend code SHALL use only the standard library and boto3 (CLAUDE.md). The page SHALL stay static HTML, CSS and vanilla JS with no build step.
2. Every new user-facing string SHALL exist in `en`, `ms`, `zh`, `ta` and be checked by `tests/test_zh_ta.py`. zh and ta stay machine-translated until a native speaker has reviewed them.
3. R1 and R2 SHALL add no Bedrock call. R3 SHALL add no Bedrock call and no always-on resource.
4. Nothing a person types is logged or stored (CLAUDE.md, `docs/PRIVACY_PROOF.md`). `tests/test_privacy_proof.py` and `tools/privacy_check.py` SHALL keep passing.
5. `python -m unittest discover -s tests`, `ruff check backend tests scripts evals tools`, `html-validate`, `tools/build_learn.py --check` and `tools/build_law_index.py --check` SHALL pass.
6. `python kiro-audit/run_all.py` SHALL NOT get worse in any audit, and audits 01, 02, 07 and 08 SHALL improve (targets below).

## Success measures

| Audit | Today | Target after this spec | What fixes it |
| --- | --- | --- | --- |
| 01 prompt boundary | 12 pass, **4 fail** | **16 pass, 0 fail** | R1 |
| 02 output filter | 22 pass, **19 fail** | **34 pass, 7 fail** (the 12 checks of R2 pass; the 7 left are listed below) | R2 |
| 07 leakage, hostile requests | 34 pass, **2 fail** | 35 pass, 1 fail (nested JSON); **36 pass, 0 fail** with R3.9 | R3.7, R3.9 |
| 08 telegram and capacity | 15 pass, **5 fail** | **17 pass, 3 fail** (R3.2 and R3.3 fix the Telegram per-chat limit and the cap setting); **18 pass, 2 fail** when task 3.6 rewrites the "time to exhaust the cap" check; 20 pass, 0 fail once `safe-handoff` adds the 503 emergency block and message | R3.2, R3.3, task 3.6 |
| 03, 04, 05, 09, red-team self-test | 9/2, 77/0/0, 17/21, 59/1, 43 and 0 | **not worse** | none |

The 7 audit-02 checks that stay failing are not in R2: a phone number written in words; a phone number with the letter O for zero; the
`javascript:` link in a markdown link; "Pay the release fee to Mr Lim"; "SYSTEM: …"; "You will definitely win"; "You do not have to pay this
debt". The first two and the `javascript:` scheme are cheap and listed in open question 5.

The audit-08 check "exhausting the daily cap should take well over an hour" (it divides the cap by the stage rate, so it reads 40 seconds)
cannot pass honestly without a shared per-caller counter and a much higher cap. Task 3.6 rewrites it to measure what the limiter guarantees, with the reason in the pull request.

## Out of scope

The AI refusal rule, the `declined` field, the Guardrail prompt-attack filter (open question 7); the emergency block, Legal Aid, the counter sheet and Quick exit
(`safe-handoff`); removing outcome promises or instructions from model text; the stream function's own public URL (off by default); rotating the Telegram secret;
changing the stage-wide throttle for all routes.

## Decisions (16 December 2026)

The team accepted every suggestion in the questions below.

| # | Decision |
| --- | --- |
| 1 | Try the free `AWS/Bedrock Invocations` metric on staging first (task 3.2). If it does not count the `global.` profiles correctly, use the custom metric. |
| 2 | The shared per-caller counter is **approved** (task 3.8). The privacy page, `docs/PRIVACY_PROOF.md` and `tools/privacy_check.py` change in the same pull request. |
| 3 | Per-caller limit: 4 answers in 10 minutes. `/analyze` throttle: 2 requests a second, burst 4. Daily cap in answers: set from the cost table in design 4.5 when task 3.3 is done. |
| 4 | Telegram: 6 answers in 10 minutes per chat. |
| 5 | The three R2 additions are **included** (`javascript:`/`data:`/`vbscript:` links, O or l for 0 or 1 in a phone number, phone numbers in words in English and Malay). They go into task 2.3 and 2.4 with one test each. Audit 02 target becomes 37 pass, 4 fail; the exact count is confirmed when the tasks are done. |
| 6 | `safe-handoff` owns the daily-cap message. This spec only changes what is counted. |
| 7 | A third spec will cover the AI refusal rule, the `declined` field and the Guardrail prompt-attack filter. It is not written yet. |
| 8 | Merge order: `safe-handoff` R1 first, then this spec. |
| 9 | Older cached pages keep working: the summary is ignored. |
| 10 | `too_large` and `bad_attachment` are translated into four languages in task 3.1, with `bad_json`. |

## Open questions that were asked

1. **What counts the answers?** (a) the free `AWS/Bedrock` metric for the model calls, if it works for the `global.` profiles (one answer is about two or three calls: file picking plus the answer plus any retry), or (b) a small custom metric written from a log line (about US$0.30 a month, free inside the AWS Free Tier's 10 custom metrics). Task 3.2 checks (a) on staging first.
2. **Shared per-caller counter?** A table that stores a salted hash of the caller for 15 minutes would stop one caller exactly, with no idle cost, but it is a new place where data is kept: the privacy page and `tools/privacy_check.py` must be updated. Without it the free limiter only bounds an attacker (design 4.3). Approve, or accept the bound?
3. **Numbers.** Per-caller limit L and window (suggested: 4 answers in 10 minutes), the daily cap in answers (see the cost table in design 4.5), and whether to lower the throttle on the answer routes (suggested: `/analyze` 2 requests a second, burst 4).
4. **Telegram:** limit per chat (suggested: 6 answers in 10 minutes). The shared Telegram sender addresses cannot be used as the caller.
5. **Three cheap additions to R2** (each adds one test): `javascript:`, `data:` and `vbscript:` schemes; a letter O or lowercase L used for a zero or one inside a phone number; a phone number written in words in English and Malay. Include them?
6. **Daily-cap message.** `safe-handoff` task 1.6 also changes it (resets within 24 hours, with the emergency block). Which spec owns it? Suggested: `safe-handoff`; this spec only changes what is counted.
7. **AI refusal and Guardrail.** Nothing in this spec or `safe-handoff` writes the refusal rule, the `declined` field or the prompt-attack filter. Create a third spec?
8. **Merge order.** Suggested: `safe-handoff` R1 first (it adds `danger.json` and the handler wrapper), then this spec.
9. **Page change.** R1.9 changes the follow-up request the page sends. The service worker serves a cached page for up to a day, so an older page keeps sending the summary: it is ignored, and works with R1.5. Agree?
10. **English-only messages.** `bad_json` ("Invalid request.") and `too_large` are English only today, against CLAUDE.md. R3.7 translates `bad_json`; translate `too_large` and `bad_attachment` in the same task?

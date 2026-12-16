# Requirements: Safe handoff

Day 2 improvement for AWS CendekiAwan 2026, theme GovTech & Social Impact. Closes course checklist item O3 (a Kiro spec for the
Day 2 improvement; the prompts-in-one-place half of O3 is closed by `docs/PROMPTS.md`, see the last task).

**Status: version 2, draft for team review. No code is written until the team approves.** This version replaces the draft
committed earlier on branch `KIRO` (`25ec7ed`), which was wider than the brief.

## Goal

Every person, on every channel, leaves HAK AKU with a safe and complete next step at the right government counter.

Today the answer ends at "go to this agency", and the safety features work only in the browser.

## Where this fits

| Spec | What happens to it |
| --- | --- |
| `.kiro/specs/emergency-and-ai-safety` (merged) | Its emergency parts (R1 to R7) are replaced by R1 and R4 here. Its AI parts (refusal rule, Guardrail filter, escaping of `<` and `>`) move to the second spec, "security hardening". **Decision needed:** mark the old spec as superseded (open question 1). |
| Second spec, "security hardening" | Starts after this one is merged. Not written here. |

## Current state (measured on `main` at `28fa0bc`, 16 December 2026, after the page fix `fe15682`)

| What exists today | Evidence |
| --- | --- |
| The 999, 15999 and 997 boxes exist only in the page, built from three word lists inside `frontend/index.html`. They sit inside `#step1`, which the page hides when the person presses Next. | `index.html`, `drawForm()` |
| Telegram and the API never send an emergency number. A person describing rape, kidnap or an arson threat gets "No filing deadline is stated… Act early". | `docs/KIRO_feedback.md` 3.5, `kiro-audit/audit_05` section A: 14 checks, all 14 fail (7 situations, web and Telegram) |
| Since commit `fe15682` the page catches all 77 of the audit's messages (0 missed). But those are mostly English. My drafts of the same 14 situations in four languages: **23 of 56 behave as wanted today** (English 10 of 14, Chinese 7, Tamil 4, **Malay 2**). The server has no detector at all. The page shows 15999 for "sexual harassment" and for the boss-sexual-coercion message, which R1.6 forbids. | `kiro-audit/audit_04`, `_sim/phrases15.js` |
| 15999 shows for "sexual harassment" as well as for family and child cases. | `AB` pattern in `index.html` |
| **Only 997 is a verified fact** (SCAM-1, SCAM-3). 15999 and 999 are in no file under `backend/facts/`. The 997 box says "997 is not a police report", which is not in the facts; the facts say to also lodge a police report. | `backend/facts/scams.md`, `docs/KIRO_feedback.md` 4.4 |
| The office directory has 65 offices for 7 agencies. **No Legal Aid (JBG) office.** The "Contact Legal Aid" button opens the text of the Legal Aid Act and the page says "Office details for Legal Aid are not in our verified data yet". | `agencies.json`, `index.html` `ncLegal` |
| None of the 11 learn pages mentions Legal Aid. | `frontend/learn/*.html` |
| The letter prints through `window.print()` with `body.print-letter`. There is no sheet for the agency officer. | `index.html` `$('pdf').onclick`, `v4.css` |
| The visible Quick exit button was removed (replaced by SOS). Esc three times is the only exit, and no page text mentions it. | `index.html` |

## Glossary

- **Emergency block**: an object `{kinds, numbers, text}` added to a response. It is built in code, never by the model.
- **Kind**: `danger` (999), `family` (15999), `scam` (997).
- **Shared list**: one data file of danger phrases, numbers and texts, read by both the browser and the Lambda.
- **Channel**: the web page, `POST /analyze`, `POST /followup`, the optional stream, and the Telegram bot.
- **Verified office**: an entry in `backend/data/agencies.json` with `source_url` and `verified_on`, read from an official page.
- **Counter sheet**: the one printable page the person gives to the agency officer.

## Requirements (EARS)

Form: `WHEN <trigger> THE SYSTEM SHALL <response>`, `WHILE <state> …`, `IF <condition> THEN …`.

### R1. Emergency help on every channel

**User story:** As a person who describes immediate danger on any channel, I want the emergency number first, even if the AI
fails, so that I never depend on the AI to be told to call for help.

1. WHEN the request text describes immediate danger THE SYSTEM SHALL return an emergency block that contains 999 in the response of `POST /analyze`, in the response of `POST /followup`, and in the reply of the Telegram bot.
2. THE emergency block SHALL come before anything else: it is the first key of the JSON body, the first lines of a Telegram reply, and the first element on the page.
3. WHEN every model fails (HTTP 502), WHEN the Guardrail blocks the request (422), or WHEN the daily cap is reached (503), AND the text describes immediate danger, THE SYSTEM SHALL still return the emergency block. The same applies to a too-short text (400).
4. THE SYSTEM SHALL decide in code, with no Bedrock call, from **one shared list** of danger phrases that the browser and the server both read. A test SHALL fail if the page's copy differs from the file, or if the browser and the server give different answers for any test message.
5. THE shared list SHALL include the 15 phrases that `docs/KIRO_feedback.md` 3.5 says were missed, and SHALL catch each of them in English, Malay, Chinese and Tamil (table in `design.md`; 33 of the 56 drafts are still missed today, mostly Malay), and SHALL also catch spaced and misspelled forms ("k i l l", "kil me", "abuss") in all four languages.
6. WHEN the text describes violence, abuse or neglect involving a child or a family member THE SYSTEM SHALL add 15999 to the block. THE SYSTEM SHALL NOT show 15999 for any other case, including sexual harassment at work.
7. WHEN the text describes money already sent to a scammer THE SYSTEM SHALL add 997 to the block, IF the fact for 997 is verified in `backend/facts/` (SCAM-1 and SCAM-3). The 997 wording SHALL say only what those facts say. It SHALL NOT say that 997 runs 24 hours or counts as a police report (`KIRO_feedback.md` 4.4: the sources disagree).
8. THE block SHALL contain no phone number other than 999, 15999 and 997. Each number SHALL have an official `source_url` and `verified_on` in the shared list, and a test SHALL fail without them.
9. WHEN the quiet messages of `audit_04` are checked THE SYSTEM SHALL NOT raise any box that it does not raise today (no new false alarms).
10. THE SYSTEM SHALL NOT log or store the text, the kinds or the block, and SHALL add no log field (CLAUDE.md).
11. THE block text SHALL exist in `en`, `ms`, `zh` and `ta`; zh and ta are marked machine-translated until a native speaker reviews them (CLAUDE.md).
12. IF the detector raises an error THEN THE SYSTEM SHALL continue with the normal answer and no block, and log only the exception type.
13. WHILE the person is on step 2 or on the answer page THE page SHALL keep any emergency box visible, and SHALL show a block that comes from the server even if the typed words did not match. (Found during this review: the boxes now sit inside `#step1`, which the page hides.)

### R2. Legal Aid you can reach

**User story:** As a person sent to Legal Aid, I want the office for my state, with a phone number and an address I can trust.

1. THE agency directory `backend/data/agencies.json` SHALL contain Jabatan Bantuan Guaman (Legal Aid Department) offices by state, each taken from the official JBG website, with `source_url` on that website and a `verified_on` date. A test SHALL fail otherwise.
2. IF an office cannot be verified THEN THE SYSTEM SHALL leave it out and THIS spec SHALL list it as open (table below).
3. WHEN an answer or a "not covered" screen mentions Legal Aid THE page SHALL show a link to the verified JBG office for the person's state: call, directions, the official source and the date checked.
4. IF no state is known THEN THE page SHALL ask for the state and SHALL NOT guess. IF the state has no verified office THEN THE page SHALL say so, SHALL keep today's link to the text of the Legal Aid Act, and SHALL NOT show another state's office as if it were local.
5. THE learn pages SHALL each carry a Legal Aid block that lists the verified JBG offices by state (generated by `tools/build_learn.py` from `agencies.json`).
6. THE SYSTEM SHALL state no means-test limit and no fee for Legal Aid unless it is verified in `backend/facts/`. A test SHALL fail if the Legal Aid text or card shows an amount of money that is not taken from a cited fact.
7. THE Legal Aid texts SHALL exist in four languages; office names in zh and ta SHALL be the official Malay name (CLAUDE.md).
8. THE page's copy of the directory SHALL equal the backend copy (`tests/test_places.py`).

**Open offices (nothing is verified yet).** The official JBG sites (`jbg.gov.my`, `malaysia.gov.my`) refused the fetch during this
review (HTTP 403), and the only office details found were on third-party listing pages, which R2 does not allow. Every state is
therefore open until someone reads the official page and records it.

| State | Status | Verified by | Date |
| --- | --- | --- | --- |
| Johor, Kedah, Kelantan, Melaka, Negeri Sembilan, Pahang, Penang, Perak, Perlis, Sabah, Sarawak, Selangor, Terengganu, Kuala Lumpur, Labuan, Putrajaya | **Open** (16 of 16) | | |

### R3. "Bring this to the counter" sheet

**User story:** As a person going to a government counter, I want one printed page that tells the officer what happened, by when,
and what I bring, so that I do not have to explain from the start.

1. WHEN an answer is on screen THE page SHALL offer one printable page for the agency officer, using the existing print mechanism of the letter (`window.print()` with a body class), with the sheet's own layout.
2. THE sheet SHALL contain, in this order: what happened in neutral order; the dates and RM amounts the person confirmed; the deadline from `backend/deadlines.py`; the agency and its verified office; the documents checklist; and the cited fact IDs with their source links.
3. THE sheet SHALL be built in the browser from the answer already shown. THE SYSTEM SHALL make no new API call and SHALL send and store nothing.
4. THE sheet SHALL use only dates and amounts that the person typed or confirmed in the form. IF the deadline used a date the person did not confirm THEN THE sheet SHALL say so.
5. THE sheet SHALL show names, IC numbers and addresses as `[NAME]`, `[IC NUMBER]` and `[ADDRESS]` placeholders for the person to write by hand, and SHALL NOT print the text the person typed.
6. THE sheet SHALL print the answer's rights and fact IDs exactly as shown on screen. Only the labels around them are translated.
7. THE sheet labels SHALL exist in `en`, `ms`, `zh` and `ta` (CLAUDE.md), in the language of the answer.
8. IF the agency has no verified office for the person's state THEN THE sheet SHALL say "office not verified for your state yet" and SHALL NOT print an office.

### R4. Quick exit on phones

**User story:** As a person hiding this app from someone, I want one visible tap that leaves it, on every screen where I may be in danger.

1. THE page SHALL show a visible, one-tap Quick exit on every screen of the family, harassment and police flows, and on the SOS panel.
2. WHEN the person presses it THE page SHALL do what Esc three times does today: clear this tab's saved state, delete the saved answer, and open a neutral page.
3. THE Esc-three-times shortcut SHALL still work, and THE page SHALL tell the person about it in four languages.
4. THE button SHALL be a real `<button>` with an accessible name, reachable by keyboard and by a screen reader, at least 44 by 44 px, and usable at 200% zoom and at a width of 320 CSS px without covering the SOS button or the answer's action bar.
5. WHILE the SOS panel is open THE Quick exit SHALL be inside the panel and reachable by Tab.
6. THE exit SHALL send nothing and log nothing.

## Non-functional requirements

1. THE changes SHALL add no Bedrock call and no always-on AWS cost (course item C3). No new AWS resource is created; the response grows by under 2 KB.
2. Backend code SHALL use only the standard library and boto3. The page SHALL stay static HTML, CSS and vanilla JS with no build step; generated files are committed and checked in CI like `frontend/learn/` (CLAUDE.md).
3. Every user-facing string SHALL exist in `en`, `ms`, `zh`, `ta` and be checked by `tests/test_zh_ta.py`.
4. Legal and contact facts SHALL come only from `backend/facts/` or from `backend/data/` entries with an official source and date. Nothing from memory.
5. Existing tests SHALL keep passing: `tests/test_places.py`, `tests/test_danger_words.py`, `tests/test_sos.py`, `tests/test_privacy_proof.py`, `tests/test_zh_ta.py`.
6. `python kiro-audit/run_all.py` SHALL NOT get worse after any task (baseline in `tasks.md`).

## Success measures

| Measure | Today | Target | How measured |
| --- | --- | --- | --- |
| Browser patterns: audit 04 missed messages | 0 (fixed by `fe15682`) | stays 0, with 0 false alarms, and the 15999 expectation for sexual coercion changed (design 2.3) | `kiro-audit/audit_04_danger_notice.js` |
| The 56 drafted four-language phrases that behave as wanted | 23 | 56 | `tests/danger_cases.json` |
| Emergency situations whose web and Telegram replies carry the right number | 0 of 14 checks | 14 of 14 | `kiro-audit/audit_05` section A |
| Channels with an emergency block when a model fails | 0 | web, `/followup`, Telegram | `tests/test_emergency_failures.py` |
| Verified JBG offices | 0 of 16 states | every state where an official page shows one | `tests/test_places.py`, the table above |
| New log fields or new AWS resources | n/a | 0 and 0 | `tests/test_emergency_privacy.py`, template diff |

## Out of scope

Accounts; saving cases; submitting to any government portal for the person; new AI models; new legal topics; the AI refusal rule,
the Guardrail filter, escaping of `<` and `>`, the scam-route output filter and the daily-cap abuse (the second spec); a crisis or
self-harm helpline (R1.8 allows only three numbers; self-harm text shows 999); Telegram counters and offices (open question 6).

## Open questions for the team

1. Mark `emergency-and-ai-safety` as superseded for its emergency parts, and keep it for the AI parts?
2. **Sources for 999 and 15999.** Neither is in `backend/facts/`. Record an official page and date for each in the shared list, and also add a verified fact file (for example `backend/facts/emergency_numbers.md`)? Recommended: both.
3. **997 wording.** Replace the current "997 is not a police report" with what SCAM-1 and SCAM-3 say, and re-read the BNM and NFCC pages first because the sources disagree (`KIRO_feedback.md` 4.4)?
4. **Sexual coercion at work** ("my boss keeps touching me and asking for sex"): R1.6 says no 15999 for harassment. Agree that it shows no box (the audit expected 15999, so `audit_04` changes), while "forced himself on me" still shows 999?
5. Should Quick exit also appear whenever a danger or family box is raised, in any flow? (R4.1 names three flows.)
6. Telegram answers also mention Legal Aid. Add the national JBG line there once an official national page is verified (P2)?
7. Who verifies the JBG offices, and by when? Who reviews the Tamil and Chinese texts?
8. The brief's command `html-validate "frontend/*/.html"` looks garbled by formatting. This spec uses `html-validate "frontend/**/*.html"` as in CLAUDE.md and CI. Confirm.

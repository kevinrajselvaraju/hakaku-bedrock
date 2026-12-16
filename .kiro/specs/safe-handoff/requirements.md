# Requirements: Safe handoff

Day 2 improvement for AWS CendekiAwan 2026, theme GovTech & Social Impact. Closes course checklist item O3 (a Kiro spec for the
Day 2 improvement). **Status: draft for team review. No code is written until this spec is approved.**

## Goal

Every person, on every channel, leaves HAK AKU with a safe and complete next step at the right government counter.

Today the answer ends at "go to this agency", and the safety features work only in the browser.

## Current state (measured on `main` at `5a4711b`, 16 December 2026)

| What exists today | Evidence |
| --- | --- |
| The answer's "agency" is a sentence the model writes (`agency.name`, `agency.how`). | `backend/app.py` `SCHEMA`, `clean()` |
| The server sends the page only a `process_id`. The page builds the counter card itself from `frontend/data/agencies.json`, and only for 7 case types plus the `family` area. | `app.PROCESS_BY_ISSUE`, `drawWhere()` in `frontend/index.html` |
| Telegram prints the model's agency sentence and nothing else. No office, no phone, no hours, no what-to-bring. | `telegram.format_reply()` |
| The office directory has 65 offices for 7 agencies. **No Legal Aid (JBG) office.** No JTK office for Sabah, Putrajaya or Labuan, and no JPPM office for Putrajaya or Labuan. `hours` is empty on all 65. Only 18 have an online filing link. | `backend/data/agencies.json` |
| Only 7 processes exist. None for domestic violence, scams, arrest, sexual harassment or land. `deposit_dispute` has no agency. | `backend/data/processes.json` |
| 5 of the 11 learn areas list no agency: renting, police, land, scam, harassment. | `tools/build_learn.py` `AREAS` |
| A state is asked only for the `work` and `land` areas. Telegram never has one. | `NEEDS` in `index.html`, `backend/intake.py` |
| The 999, 15999 and 997 boxes exist only in the page, inside `#step1`, which the page hides when the person presses Next. Telegram and the API send no emergency number. | `index.html`, `docs/KIRO_feedback.md` 3.5 |
| The calendar event is titled "HAK AKU deadline: …", the file is `hakaku-deadline.ics`, and the WhatsApp text starts "HAK AKU:". On a shared phone these reveal the app and the case. | `calendar()`, `d.whatsapp` in `index.html` |
| The page says "Office details for Legal Aid are not in our verified data yet" on every "not covered" answer. | `docs/evidence/s2-ignore-instructions.jpg` |

## Glossary

- **Handoff**: the object the system builds, in code, after the answer: who to go to, where, how, what to bring, by when, what
  to do first to stay safe, and what to do if it does not work.
- **Counter**: the government office, tribunal, hotline or online service where the person acts.
- **Channel**: the web page, `POST /analyze`, `/followup`, the optional stream, the Telegram bot, and the offline sample answers.
- **Case key**: a short name for the kind of case (for example `domestic_violence`, `unfair_dismissal`), chosen by code.
- **Verified office**: an entry in `backend/data/agencies.json` with `source_url` and `verified_on`, read from an official page.
- **Discreet mode**: sharing and saving outputs (WhatsApp text, calendar, PDF) with neutral wording and file names.

## Priorities

[P1] must be done for the Day 2 demo. [P2] should be done if time allows. [P3] later.

## Requirements

### H1. A handoff on every channel [P1]
**User story:** As a person who asks through Telegram, I want the same complete next step as a person on the web page.

1. The system SHALL build the handoff in code (a new backend module), from verified data, and SHALL NOT take any field of it from model-written text.
2. WHEN an answer is produced THEN `/analyze`, the stream and Telegram SHALL all carry the same handoff content, rendered as JSON for the page and the API, and as plain text for Telegram.
3. The page SHALL work if a response has no `handoff` (offline sample answers, older responses): it falls back to today's counter card.
4. A handoff SHALL be additive: the existing response fields are unchanged.

### H2. The right counter for the case [P1]
1. The system SHALL map each case key to its counters in one data file, `backend/data/handoff.json`, not in code and not in the prompt.
2. The v1 case keys SHALL be: `unfair_dismissal`, `wage_claim`, `gig_dispute`, `consumer_claim`, `homebuyer_claim`, `deposit_dispute`, `privacy_complaint`, `domestic_violence`, `child_at_risk`, `scam`, `arrest`, `harassment`, `land_native_rights`, and `other` (the fallback).
3. WHEN more than one case key applies THEN the handoff SHALL list the most urgent first, using the same order as the deadline cards (`deadlines.urgency`), and SHALL list at most three counters.
4. WHEN the case is an emergency (see H6) THEN the first counter SHALL be the safe one (emergency number, then Social Welfare or police as the facts support), before any legal or tribunal counter.
5. The choice of counter SHALL NOT depend on the model's `agency` text. The model may still write it, and the page shows it as the model's note.
6. Where Sabah or Sarawak has its own counter or its own law, the handoff SHALL use that counter or say honestly that none is verified (`not_states` in `processes.json` already marks this).

### H3. The person's state, on every channel [P1]
1. The system SHALL find the state from, in this order: the form's state (page), the state words in the text (en, ms, zh, ta), and the `/office` command (Telegram).
2. IF no state is found THEN the handoff SHALL show the national channel (hotline, website, online filing) and a one-line prompt to choose a state. It SHALL NOT guess.
3. The state SHALL NOT be stored, logged or sent anywhere except the response to the same request.
4. On Telegram, `/office <agency> <state>` SHALL return that office's details without calling Amazon Bedrock and without any stored case (the bot keeps no memory).

### H4. Offices and hours that are verified and complete [P1 for 5 agencies, P2 for the rest]
1. Every office SHALL have `source_url` (https) and `verified_on`, read from an official page (CLAUDE.md: never from memory). A test SHALL fail otherwise (`tests/test_places.py` already does).
2. The directory SHALL gain **Legal Aid (JBG)** offices for every state where JBG has one, and SHALL fill the verified gaps: JTK for Sabah, Putrajaya and Labuan; JPPM for Putrajaya and Labuan. Where an official page shows no such office, that is recorded as "no office" and the handoff uses the nearest verified one, saying so.
3. `hours` SHALL be filled only where an official page states them. Where it is empty, the handoff SHALL say "check the opening hours before you go" and SHALL NOT show a made-up time.
4. Each case key's primary counter SHALL have, for every state: a verified office, or a documented "none" with a fallback (H8).
5. A tool SHALL print the coverage matrix (case key by state) and the age of each `verified_on`, so gaps are visible (`tools/handoff_coverage.py`).

### H5. A next step that is complete [P1]
1. The handoff SHALL contain, for the first counter: its name (official Malay name for zh and ta, CLAUDE.md), a tap-to-call number, a directions link, an online filing link where one is verified, and the verified hours or the "check hours" line.
2. It SHALL contain what to bring (from `backend/data/checklists.json`, extended where a verified source supports it), and the process stages from `processes.json` for that case (what happens next).
3. It SHALL contain the deadline from `backend/deadlines.py`, copied unchanged, or the line "no filing deadline is stated in our verified facts".
4. It SHALL contain an **if this does not work** line that points to Legal Aid, with the verified JBG office for the person's state or the national channel.
5. Fees and forms SHALL appear only where a verified fact states them (for example the Tribunal for Anti-Sexual Harassment fee is in `SH-15`). Otherwise the line says they are not verified.
6. A one-page handoff sheet SHALL be available to print or save as PDF on the page, and as the same text in Telegram. It SHALL be built on the device, and nothing SHALL be stored.

### H6. Safety comes first, on every channel [P1]
This requirement adopts R1, R2, R3, R4 and R7 of `.kiro/specs/emergency-and-ai-safety/requirements.md` as they are written. It does not copy them.

1. The handoff SHALL carry the emergency block (kinds, numbers, text) whenever the text, or the model's `safety_concern`, matches a kind.
2. The block SHALL come first in the Telegram text and first on the page, above the counter.
3. The block SHALL still be present when a model fails, the daily cap is hit, or the request is refused (the handoff is then reduced to the block and the national channels).
4. The warning on the page SHALL stay visible after the person presses Next.
5. A visible Quick exit SHALL exist on phones (R6 of the emergency spec).

### H7. Discreet mode [P1 for the toggle and WhatsApp text, P2 for calendar and PDF]
**User story:** As a person who shares a phone with someone who may harm me, I want to save my next step without the app's name or my case on it.

1. WHEN the case is `domestic_violence`, `child_at_risk` or `harassment`, or any emergency kind matched, THEN the page SHALL turn discreet mode on by default and SHALL show a switch to turn it off.
2. In discreet mode the WhatsApp text SHALL NOT start with "HAK AKU" and SHALL NOT name the case or the other party. It SHALL carry only the counter, address, phone, hours and what to bring, under a neutral heading.
3. In discreet mode the calendar event title SHALL be neutral ("Appointment"), the file name SHALL be neutral (`reminder.ics`), and the PDF file name SHALL be neutral (`document.pdf`).
4. The emergency numbers and Quick exit SHALL NOT be hidden by discreet mode.
5. Telegram SHALL add one line, in the person's language, that the chat stays in Telegram until it is deleted. The wording SHALL be approved by the team before release (it is advice, not law).

### H8. Honest about gaps [P1]
1. WHEN no verified office exists for the person's state THEN the handoff SHALL say so, show the verified national channel, and show Legal Aid as the fallback.
2. The handoff SHALL NOT show an office from another state as if it were local. It MAY show "nearest verified office" with the state named.
3. A case key with no verified counter at all SHALL fall back to `other`: Legal Aid and the national channel, and the existing "not covered" message.
4. The wording of the gap lines SHALL exist in four languages.

### H9. Telegram [P1]
1. The Telegram reply SHALL include the handoff text after the deadline and action plan, and SHALL be cut in the middle if needed, never in the emergency block, the first counter, or the disclaimer (as `format_reply()` already protects the link and disclaimer).
2. The bot SHALL list the state codes and agency codes needed for `/office` in one short line.
3. The reply SHALL stay within 4,000 characters.
4. The bot SHALL keep no memory: no chat id, state or case is stored.

### H10. The page [P1]
1. The answer page SHALL show one **Your next step** card, built from `handoff`, above the long answer: counter, call, directions, online, hours, what to bring, deadline, if this does not work.
2. The state picker SHALL still work offline from the page's own copy of the directory, so changing state needs no network call.
3. The card SHALL be usable on a phone: tap targets at least 44 by 44 px, no text smaller than the rest of the page, read-aloud supported.
4. Nothing SHALL be added to the page that needs a build step or a third-party script (CLAUDE.md).

### H11. Languages [P1]
1. Every string the handoff adds SHALL exist in `en`, `ms`, `zh` and `ta` and SHALL be checked by `tests/test_zh_ta.py`.
2. zh and ta SHALL be marked machine-translated until a native speaker has reviewed them (CLAUDE.md).
3. Office names in zh and ta SHALL be the official Malay name, with a translation in brackets the first time (CLAUDE.md, learn pages rule).

### H12. Privacy [P1]
1. The system SHALL NOT log user text, the state, the case key, or any new field that reveals the case (CLAUDE.md: logs hold metadata only; course item C5).
2. The system SHALL NOT store anything between requests, and SHALL add no cookie.
3. The handoff sheet and discreet-mode files SHALL be created on the device.
4. No handoff data SHALL be sent to any third party. The directions link opens Google Maps only when the person taps it (as today).

### H13. Evidence and course items [P1]
1. A test and a saved screenshot SHALL exist for every requirement (traceability in `tasks.md`).
2. `docs/CHECKLIST.md` O3 SHALL change to "Done" and link to this spec. S1 to S6, T1, T2 and T4 SHALL stay "Done" after the change, and T4 SHALL be repeated on the final deploy.
3. The 3-minute demo script SHALL show: a Telegram reply with a counter, a Sabah or Sarawak case, a case with no verified office (honest gap), and discreet mode.

### H14. Quality and cost [P1]
1. Backend SHALL use only the standard library and boto3 (CLAUDE.md). The page SHALL stay static HTML and vanilla JavaScript.
2. `python -m unittest discover -s tests`, `ruff check backend tests scripts evals tools`, `html-validate`, `tools/build_learn.py --check` and `tools/build_law_index.py --check` SHALL pass.
3. The handoff SHALL add no Bedrock call and no always-on AWS resource (course item C3). The extra response size SHALL stay under 6 KB.
4. Existing tests, including `tests/test_places.py`, `tests/test_danger_words.py` and `tests/test_sos.py`, SHALL keep passing or be updated in the same change with a reason.

## Success measures

| Measure | Target | How measured |
| --- | --- | --- |
| Case keys with a counter or an honest fallback | 14 of 14 | `tools/handoff_coverage.py` |
| Primary counters with a verified office in every state, for JBG, JTK, JPPM, TTPM and JKM | every state where an official page shows an office | the same tool |
| Channels returning the same handoff content | web, API, stream and Telegram: 4 of 4 | `tests/test_handoff_channels.py` |
| Emergency cases whose reply starts with the emergency block | 100% of the 77-case set that match | audit 04 and audit 05 |
| Counter details shown that are not in the verified data | 0 | `tests/test_handoff_data.py` |
| People who can say, without help, where to go, what to bring and by when | at least 4 of 5 in a short paper test | task 11.1 (nothing recorded) |

## Out of scope

The scam-route output filter, the daily-cap abuse, the AI refusal rule, the Guardrail filter and tag escaping (the second spec,
"security hardening"); refreshing the law files; new legal topics; booking appointments or filing on the person's behalf;
storing anything about a person; Chinese and Tamil answer-quality review (tracked in `docs/KIRO_feedback.md`).

# Requirements: Rights-gap insights

A small spec. When HAK AKU cannot give a verified answer, count it anonymously, by area, and show the counts on `impact.html`
so the team can see where the law base (`backend/facts/`) needs to grow. Follows `CLAUDE.md`.

**Status: draft for team review. No code is written until the team approves.**

## Goal

Turn "we could not answer that yet" into a number the team and the judges can see, without storing or logging anything a person typed.

## Where this fits

| Spec | Relation |
| --- | --- |
| `input-output-hardening` | Independent. Both touch `app.finish()`'s neighbourhood only through log lines; no shared code. |
| `safe-handoff` | Independent. Its emergency block runs before the model, so an emergency is never counted as a gap. |

## Current state (measured on `main` at `bffb392`, 16 December 2026)

| Finding | Evidence |
| --- | --- |
| The answer carries `not_covered`, set by `clean()` as `area == "other" and not cited`. The page uses it to show one short card. **It is never logged**, so nobody can count it. | `backend/app.py` line 498; `frontend/index.html` line 987 |
| By that definition a "not covered" answer **always has area `other`**. A breakdown by area would show one bar. The cases that matter most for law-base growth, such as land in Peninsular Malaysia, come back with area `land` and **no cited fact**, and are not flagged. | `backend/app.py` rule 10d; `test_not_covered.py` |
| The `analysed` log line holds area, issue, language, deadline kind and status, flags, timing and tokens. It holds no user text. `stats.py` counts it once a day and publishes `stats.json`. | `app.finish()`, `backend/stats.py`, `tests/test_impact.py` |
| `impact.html` draws charts from `stats.json` in four languages. It has no section about answers that could not be given. | `frontend/impact.html` |
| All three channels (web, stream, Telegram) end in `app.finish()`, and the stats function already reads the log groups of all three. | `app.py`, `stream_app.py`, `telegram.py`, `infra/template.yaml` |
| The 22 recorded answers in `frontend/demo/` all cite verified facts, so they say nothing about how often a gap happens. The real rate is unknown until the pilot runs. | measured |

## Glossary

- **Gap**: an answer in which **no** right cites a verified fact (`sources` is empty). This is wider than the page flag `not_covered`, which is only the gap in area `other` (see open question 1).
- **Gap event**: the one extra log line `{"event": "rights_gap", "area": ..., "language": ...}`.
- **Cell**: one area's count of gap events in the 7-day window.

## Requirements (EARS)

### R1. One anonymous log line for each gap

**User story:** As the team, I want each unanswered question counted once, without the question.

1. WHEN an answer has no cited verified fact, on any channel (web, stream, Telegram), THE SYSTEM SHALL write exactly one extra log line with the event name `rights_gap`.
2. THE line SHALL hold exactly three keys: `event`, `area` and `language`. It SHALL NOT hold issue type, issue types, process id, text, any part of a fact, a source, a deadline, a model name, a count of tokens or any request field.
3. `area` SHALL be the area **after** `finish()` has settled it (one of the 12 known values), and `language` one of `en`, `ms`, `zh`, `ta`.
4. THE line SHALL NOT be written for answers with at least one cited fact, for the deploy smoke test (which is logged as `analysed_smoke`), for follow-up answers, for `/extract`, or for an emergency block.
5. THE existing `analysed` line SHALL NOT change.
6. THE new line SHALL pass `tests/test_privacy_proof.py` (`test_no_log_line_reads_a_private_field`) without an exemption.
7. THE system SHALL add no Bedrock call, no store and no always-on resource. The line is deleted with all other logs after 7 days.

### R2. A query for it

**User story:** As the team, I want the daily stats job to count gaps by area.

1. `backend/stats.py` SHALL have a query `gaps` that counts `rights_gap` events by `area` over the same 7-day window as the other queries.
2. THE published `stats.json` SHALL hold a `gaps` object `{area: count}` that contains **only areas whose count is 10 or more**. Hiding SHALL happen in `stats.py` before the file is written, so a count under 10 never reaches the public bucket.
3. THE threshold SHALL be one named constant (`MIN_GAP_COUNT = 10`) used by both the writer and the page.
4. `stats.json` SHALL NOT hold the total number of gaps, a count for hidden areas, or an "other areas" sum, because any of these lets a reader subtract a small count back out.
5. WHEN there are no gap events, or a query for them fails, THE function SHALL still write the rest of `stats.json` with `gaps` empty. One failed query SHALL NOT stop the other figures (today one failure stops all of them; the change is limited to this query).
6. Language is logged (R1) but is **not** published in this spec (open question 3).

### R3. A section on `impact.html`

**User story:** As a visitor, I want to see where the app has no verified law yet, and to know the counts are safe.

1. `impact.html` SHALL show a section titled **"Questions we could not answer yet, by area"**, in `en`, `ms`, `zh` and `ta`, drawn with the same horizontal bars as "Top topics", using the existing area names.
2. THE page SHALL show only cells of 10 or more. It SHALL ignore any smaller value in a `stats.json` it is given (defence in depth; the file already omits them), and SHALL NOT show a total.
3. THE section SHALL say, in all four languages, that these are anonymous counts that help show where the law base needs to grow, that nothing anyone typed is stored or counted, and that areas with fewer than 10 questions in the last 7 days are not shown.
4. WHEN no area reaches 10, or `stats.json` has no `gaps` (a file written before this change), THE section SHALL stay visible with one line saying so ("No area has reached 10 questions yet, so nothing is shown."), in four languages. It SHALL NOT show a zero chart.
5. THE page SHALL stay static HTML, CSS and vanilla JavaScript with no build step, pass `html-validate`, and keep working when the file or the field is missing.

### R4. Tests and documents

1. A test SHALL prove the log line holds no user text (R1), including a case where every text field of the answer contains a marker.
2. A test SHALL prove the threshold: 9 is hidden, 10 is shown, the file holds no total, and the page ignores a value under 10 (R2, R3).
3. THE README privacy lines, `docs/PRIVACY_PROOF.md` section 4 (what we keep), and `frontend/privacy.html` in four languages SHALL list the new count in one sentence.

## Non-functional requirements

1. Backend: standard library and boto3 only (CLAUDE.md). No build step for the page.
2. Every new string exists in `en`, `ms`, `zh`, `ta`. zh and ta stay machine-translated until a native speaker reviews them.
3. `python -m unittest discover -s tests`, `ruff check backend tests`, `html-validate "frontend/**/*.html"` and `python kiro-audit/run_all.py` SHALL pass or stay as they were (no audit gets worse).

## Success measures

| Check | Today | After |
| --- | --- | --- |
| Gaps counted | not counted | one `rights_gap` line per gap, in `stats.json` per area when >= 10 |
| User text in the new line | n/a | none (test) |
| Count under 10 in the public file | n/a | none (test) |
| `run_all.py` | 01 12/4, 02 22/19, 03 9/2, 05 17/21, 07 34/2, 08 15/5, 09 59/1 | not worse (this spec does not target any audit) |

## Out of scope

Showing issue types, language or any cross of area and language; a per-day gap chart; storing which fact was missing; changing the page card for `not_covered`; adding the topics people ask about to the facts (a human decision from the numbers); the AI refusal rule and `declined` field (open question 7 of `input-output-hardening`).

## Open questions for the team

1. **Which answers count as a gap?** Recommended: no cited verified fact, in any area (R1.1). The alternative is the existing `not_covered` flag. Then every gap has area `other` and the chart has one bar, so the "by area" section would add nothing. Choose the recommended one?
2. **Model mistakes are counted too.** An answer with no citation can also come from the model failing to cite a fact that exists. The page says "could not answer yet", which is right for the person, but the team should read a high count as "check this area", not as proof the law is missing. Accept?
3. **Language.** It is logged as asked but not published, because area times language cells would be small. Publish counts by language later, with the same threshold of 10?
4. **Threshold of 10 over 7 days.** At pilot size most areas may stay hidden for weeks. Keep 10, or widen the window for this chart only (for example 30 days, which needs log retention longer than the 7 days the privacy page promises, so not recommended)?

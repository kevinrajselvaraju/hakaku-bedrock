# Design: Safe handoff

Implements `requirements.md` (H1 to H14). Read against `main` at `5a4711b`. **Draft for team review: no code is written until approval.**

## 1. Overview

The answer today ends with a sentence the model wrote. The new **handoff** is built in plain code from verified data, after the
answer, and travels with the answer on every channel. It names the counter for this case and this state, gives everything needed
to act there, and says what to do if it does not work. Safety (emergency numbers, a visible exit, discreet sharing) is part of it,
not a separate screen.

Three decisions shape everything:
1. **Code builds the handoff, not the model.** The model's `agency` text stays as a note. This keeps every phone number, address,
   hour and fee traceable to a source (CLAUDE.md) and makes Telegram and the page identical.
2. **One data file says who handles what.** `backend/data/handoff.json` maps case keys to counters. Offices stay in
   `agencies.json`, stages stay in `processes.json`. No counter is named in the prompt or in code.
3. **Nothing is remembered.** The state comes from the request, the Telegram `/office` command carries what it needs in the message,
   and the sheet is built on the device.

### Today and target

```mermaid
flowchart LR
  subgraph Today
    M1[Model writes agency sentence] --> W1[Web: page builds a card from process_id for 7 case types]
    M1 --> T1[Telegram: prints the sentence]
  end
  subgraph Target
    A[Answer + deadline from code] --> H[handoff.build: case keys, state, counters, bring, stages, fallback]
    E[Emergency block] --> H
    D[(handoff.json, agencies.json, processes.json, checklists.json)] --> H
    H --> W2[Web: Your next step card + sheet + discreet mode]
    H --> T2[Telegram: text + /office command]
    H --> S[Stream and API: same JSON]
  end
```

### Request flow

```mermaid
sequenceDiagram
  participant P as Person
  participant C as Channel (page or Telegram)
  participant L as Lambda
  participant B as Bedrock
  P->>C: What happened (and a state, if known)
  C->>L: request
  L->>L: emergency kinds from text (no AI)
  L->>B: answer (unchanged)
  B-->>L: rights, plan, issue types
  L->>L: deadlines (code), case keys (code), state (code)
  L->>L: handoff.build from verified data
  L-->>C: answer + handoff (+ emergency block)
  C-->>P: next step card or text, then the rest
  P->>C: "/office jbg selangor" (Telegram, optional)
  C->>L: command only
  L-->>C: office details, no AI call, nothing stored
```

## 2. Components

### 2.1 Data files

**`backend/data/handoff.json`** (new, copied to `frontend/data/handoff.json`, equality checked by `tests/test_places.py`)

```json
{
  "version": 1,
  "states": [
    {"code": "selangor", "name": "Selangor", "region": "Peninsular",
     "aliases": {"en": ["selangor", "shah alam"], "ms": ["selangor"], "zh": ["雪兰莪"], "ta": ["சிலாங்கூர்"]}}
  ],
  "map": [
    {"when": {"issue": "unfair_dismissal"}, "case": "unfair_dismissal"},
    {"when": {"area": "scam", "cites": "SCAM-"}, "case": "scam"}
  ],
  "child_words": {"en": ["child", "kid", "baby"], "ms": ["anak", "bayi"], "zh": ["孩子", "儿童"], "ta": ["குழந்தை"]},
  "cases": {
    "domestic_violence": {
      "rank": 0,
      "emergency_first": true,
      "discreet": true,
      "counters": [
        {"role": "primary",  "agency": "jkm",  "process": "domestic_violence"},
        {"role": "report",   "agency": "pdrm"},
        {"role": "fallback", "agency": "jbg"}
      ],
      "first_safe_step": {"en": "...", "ms": "...", "zh": "...", "ta": "..."},
      "bring": "domestic_violence",
      "sources": ["DV-4"]
    }
  }
}
```

- `map` holds the rules of section 2.4 (so the table is data, not code).
- `rank` follows the order of `deadlines.urgency` (emergencies first). `cases` has the 14 keys of H2.2, with `other` as the fallback.
- `states` has the 16 values already used by the page (`STATES` in `index.html`), with name aliases per language. A town is added as an
  alias only when it belongs to one state without doubt (a test checks that no alias appears in two states).
- `agency` values must exist in `agencies.json`; `process` values must exist in `processes.json` (a test checks both).
- `sources` lists fact IDs that justify the routing (for example `DV-4`: a social welfare officer can issue an emergency protection
  order and no police report is needed). A test checks every ID exists in `FACT_INDEX`.
- `first_safe_step` and gap lines are advice text, not law. They are marked "team-written, to be reviewed" in the file and reviewed
  by the team before release (open question 6).

**`backend/data/agencies.json`** (extended, same schema as today: `id, agency, name_en, name_ms, state, address, phone, website,
online_filing_url, hours, source_url, verified_on`; `tests/test_places.py` keeps checking it)
- New agencies: `jbg` (Legal Aid), `pdrm` (police: a national entry with `state: "National"`, because there is no verified list of
  stations), `nsrc` (997), and the others the 14 case keys need and an official page supports.
- Filled gaps: JTK for Sabah, Putrajaya and Labuan; JPPM for Putrajaya and Labuan; JBG offices; `hours` where an official page gives them.
- A missing office is written down as a documented gap (`handoff_coverage.py` prints it), never filled by guess.

**`backend/data/processes.json`** (extended, same schema): add `domestic_violence`, `child_at_risk`, `scam`, `arrest`,
`harassment`, `land_native_rights`, and give `deposit_dispute` its agency. Every stage keeps `source_url` and four-language names
(`tests/test_places.py` already enforces this).

**`backend/data/checklists.json`**: add `scam`, `harassment`, `child_at_risk`, `land_native_rights` lists (four languages each).

### 2.2 `backend/handoff.py` (new, standard library only)

| Function | Purpose |
| --- | --- |
| `case_keys(data)` | Case keys for an answer, from `issue_types`, `area` and the emergency kinds, sorted by `rank`. At most three. Rules in 2.4. |
| `find_state(text, form_state, lang)` | The state from the form value, else the state words in the text (all four languages), else `None`. Returns `(state, source)`. Ambiguous text (two states) returns `None`. |
| `office_for(agency, state)` | The verified office for that state; else `None` and the reason (`no_office`, `outside_scope`, `unverified`). |
| `build(data, ctx, kinds)` | The handoff dictionary (2.3). Pure function of the answer, the request and the data files. |
| `render_text(h, lang, discreet=False)` | Plain text for Telegram, the page's copy button and the sheet. Discreet mode drops the app name and the case. |
| `office_reply(args, lang)` | The `/office <agency> <state>` reply. No model call. Lists valid codes on a bad command. |
| `coverage()` | The matrix used by `tools/handoff_coverage.py`. |

All data files are loaded once at import (like `agencies.json` in `intake.py`'s pattern). A failure to build returns `None`
and the response simply has no `handoff`.

### 2.3 The handoff object

```json
{
  "version": 1,
  "state": "Selangor",
  "state_source": "text",
  "emergency": {"kinds": ["danger"], "numbers": [{"number": "999", "tel": "tel:999"}], "text": "..."},
  "first_safe_step": "If anyone is in danger now, call 999. ...",
  "counters": [
    {
      "role": "primary",
      "agency": "jkm",
      "name": "Social Welfare Department (JKM)",
      "office": {"address": "...", "phone": "...", "tel": "tel:...", "hours": null,
                 "hours_note": "Check the opening hours before you go.",
                 "maps_url": "https://www.google.com/maps/search/?api=1&query=...",
                 "online_url": null, "website": "...",
                 "source_url": "https://...", "verified_on": "2026-12-06"},
      "gap": null,
      "process_id": "domestic_violence",
      "stages": [{"name": "...", "what_to_bring": ["..."], "source_url": "https://..."}],
      "bring": ["..."],
      "fees": null
    },
    {"role": "fallback", "agency": "jbg", "name": "Legal Aid (Jabatan Bantuan Guaman)", "office": {...}, "gap": null}
  ],
  "deadline": {"kind": "rule", "status": "urgent", "headline": "...", "last_day": null},
  "if_not_working": "If this does not work, contact Legal Aid ...",
  "discreet_default": true,
  "share_text": "Appointment details: ...",
  "sources": ["DV-4", "https://..."]
}
```

- `gap` is `null` or one of `no_office_for_state`, `no_state_given`, `outside_scope` (Sabah or Sarawak), `unverified`. The page and the
  Telegram text map each to a fixed, translated sentence (H8).
- `deadline` is copied from `finish()` unchanged (H5.3). The handoff never computes a date.
- `share_text` is always built in code and is neutral. The page uses it for the WhatsApp button in discreet mode.
- Size: at most 3 counters; stages only for the primary counter; target under 6 KB (H14.3, a test checks the longest case).

### 2.4 Case keys: how code decides

| Source in the answer | Case key |
| --- | --- |
| `issue_types` contains `unfair_dismissal` | `unfair_dismissal` |
| `wage_claim` | `wage_claim` |
| `gig_deactivation` or `gig_dispute` | `gig_dispute` |
| `consumer_claim` | `consumer_claim` |
| `homebuyer_claim` | `homebuyer_claim` |
| `deposit` | `deposit_dispute` |
| `arrest` | `arrest` |
| `domestic_violence` | `domestic_violence` |
| area `privacy` | `privacy_complaint` |
| area `scam` and the answer cites a `SCAM-` fact (as `finish()` already tests) | `scam` |
| area `land` | `land_native_rights` |
| area `harassment` | `harassment` |
| emergency kind `welfare` (from the emergency spec) and the text contains a child word from a short list kept in `handoff.json` (child, kid, anak, baby, 孩子, 儿童, குழந்தை) | `child_at_risk` |
| anything else | `other` |

This table is data (`handoff.json` `map`), not code, so Kevin can change it without touching Python. The existing
`app.PROCESS_BY_ISSUE` and `app.process_id()` stay as they are; the handoff reads them.

### 2.5 State detection

1. Page: the value of the state picker or the `[Location: X]` prefix (already sent for `work` and `land`). The page SHALL also send the
   picker value for every area once the person has chosen one (`state` field in the request, validated against the 16 names).
2. Text: `find_state()` looks for each state's aliases (whole word, case-insensitive) in the situation text. One match gives the state.
   Two or more different states give `None` (for example a person who moved).
3. Telegram: the first message has only the text. If no state is found, the reply ends with the line "Send /office <agency> <your state> for the
   nearest office" and lists the codes. The next message carries everything the bot needs.
4. `intake.region()` (Peninsular, Sabah, Sarawak) stays for the law text. The handoff uses `region` only to decide `outside_scope`
   (`not_states` in `processes.json`).

### 2.6 Where the handoff is attached

- `app.finish()` adds `data["handoff"]` after `data["deadline"]`, `data["process_id"]` and `data["checklist"]` exist, inside a
  `try`. On an exception: `print(json.dumps({"event": "handoff_error", "error": type(e).__name__}))`, no handoff, the answer still returns.
- `stream_app.py` already sends `app.finish(...)`, so the stream carries the handoff with no change.
- `telegram.format_reply()` takes the handoff's text and places it after the action plan, before the disclaimer. The text is cut in the
  middle first (as today), never the emergency block, the first counter or the disclaimer.
- `telegram.reply_for()` gains `/office`. `parse()` already returns an unknown `/word` as `command` with the rest as text, so the
  change is one `if command == "/office": return handoff.office_reply(rest, lang)` before the analysis path.
- The emergency block comes from `.kiro/specs/emergency-and-ai-safety` (design 2.3). `handoff.build` takes the kinds as an argument.
  If that module is not built yet, `kinds` is empty and the rest still works (open question 1).

### 2.7 Page

1. **Your next step** card: one new `<section>` above the long answer, drawn from `d.handoff`. Order: emergency block, first safe step,
   counter name, Call, Directions, File online, hours or the check-hours line, bring list, deadline, if this does not work.
2. **State picker** stays, reads `frontend/data/agencies.json` and `frontend/data/handoff.json`, and redraws with no network call.
   `drawWhere()` is changed to read counters from `d.handoff.counters` (and from `handoff.json` when the state changes), and keeps its
   current behaviour as the fallback when `d.handoff` is missing (H1.3).
3. **Sheet**: `Download sheet` builds a one-page printable section from the handoff and calls `window.print()`, the same way the
   letter PDF does today.
4. **Discreet mode** (H7), a switch under the card:
   - the WhatsApp button uses `handoff.share_text` instead of `d.whatsapp`;
   - `calendar()` builds the event with `SUMMARY:Appointment`, a description of "Bring your documents", and `download="reminder.ics"`;
   - before `window.print()`, `document.title` is set to a neutral title (the browser uses it as the PDF file name), and restored after
     `afterprint`;
   - on by default for `domestic_violence`, `child_at_risk`, `harassment` and when an emergency kind matched; off otherwise.
5. No new library, no build step; the code is added to `index.html` in the same style, in the existing inline script (CLAUDE.md).
6. `sw.js`: add `data/handoff.json` to `SHELL` and bump the cache name.

### 2.8 Telegram text (example, English)

```
⚠ If anyone is in danger now, call 999. Talian Kasih 15999.

DEADLINE
...
WHAT TO DO
1. ...

YOUR NEXT STEP
Social Welfare Department (JKM), Selangor
Phone: 03-... · Address: ...
Hours: check before you go
Bring: ID card, photos of injuries, ...
If this does not work: Legal Aid (JBG) Selangor, 03-...

Send /office jbg selangor for another office. Codes: jbg jkm jppm jtk ttpm ...
This chat stays in Telegram until you delete it.

Legal information only, not legal advice. ...
```

## 3. Data verification workflow (the large part)

Directory work follows CLAUDE.md and `backend/facts/README.md`: read the official page, record `source_url` and `verified_on`, put anything
unchecked in a gap list. Notes from the review (`backend/facts/README.md`): official files can be old reprints, and some official sites
fail their certificate check (do not bypass the warning, verify another way). The people doing it need an assigned set of agencies; the
coverage tool is how everyone sees progress.

Priority order for v1 (each needs an official page found first): JBG offices; JKM (complete, add hours); PDRM and 997 as national
entries; JTK Sabah, Putrajaya, Labuan; JPPM Putrajaya, Labuan; the Tribunal for Anti-Sexual Harassment counter (the facts say its counters
are "not verified", so until found the handoff shows the gap and Legal Aid).

## 4. Error handling

| Situation | Behaviour |
| --- | --- |
| `handoff.build` raises | answer returned without `handoff`; `handoff_error` logged with the exception type only; page and Telegram use today's output |
| No state found | national channel, "choose your state" line, `gap: no_state_given` |
| Office missing for the state | `gap: no_office_for_state`, nearest verified office named with its state, Legal Aid shown |
| Sabah or Sarawak and the process is peninsular only | `gap: outside_scope`, Legal Aid and the state labour or land department are named only if verified |
| `/office` with a wrong code or state | one short message in the person's language listing valid codes; no model call |
| Every model fails or the cap is hit | the handoff is reduced to the emergency block (if any) and the national channels for `other`; no stages |
| Directory data fails the tests | CI fails; nothing deploys |

## 5. Testing

New tests (unittest, in CI):
- `tests/test_handoff_data.py`: schema; every `agency`, `process`, fact ID and state alias resolves; no alias in two states; every counter
  has `source_url` and `verified_on`; every case key has a fallback; the four-language fields exist; page copy equals backend copy.
- `tests/test_handoff_build.py`: the case-key table (each row); state detection in en, ms, zh, ta, including an ambiguous text;
  ordering by `rank`; the maximum of three counters; Sabah and Sarawak `outside_scope`; gaps are honest (no office is invented); the
  deadline is identical to the one in the answer; size under 6 KB for the longest case.
- `tests/test_handoff_channels.py`: `/analyze`, the stream and Telegram carry the same counter names and offices for the same case;
  Telegram text is under 4,000 characters, starts with the emergency block when there is one, and never cuts the first counter;
  `/office` makes no Bedrock call and stores nothing.
- `tests/test_handoff_discreet.py` (Node, skipped if missing, like `test_sos.py`): the neutral share text has no "HAK AKU" and no case
  word; the calendar title and the file names are neutral; emergency numbers stay visible.
- `tests/test_zh_ta.py`: extended for every new string. `tests/test_places.py`: extended with `handoff.json` copy equality and the new
  fields. A leakage check (extend `kiro-audit/audit_07`) proves no new log field reveals the case or state.
- `python tools/handoff_coverage.py --check`: fails if any case key lacks a primary counter, a fallback, or a documented gap.

Live checks (saved to `docs/evidence/`): a real Telegram conversation (answer, then `/office`); the page at 375 by 812 for a
domestic-violence case in discreet mode, a Sabah case, and a case with an honest gap; the PDF file name; the four mentor inputs again.

## 6. Decisions and alternatives

| Decision | Chosen | Alternatives | Why |
| --- | --- | --- | --- |
| Who builds the counter | Code, from verified files | Model writes it; model picks from a list in the prompt | The model cannot be trusted with numbers (the scrubber already deletes numbers it writes). Code is testable and identical on every channel. |
| Where the case-to-counter map lives | `handoff.json` | Python dict; prompt | Team can edit it without code; one place; tests read it. |
| Telegram state | `/office <agency> <state>` in the next message | Store the state per chat; ask in a menu with callback buttons | Storing a state breaks "nothing stored". Callback buttons need state in a callback id. A command is stateless and works without new infrastructure. |
| State detection | Aliases in `handoff.json` | Ask every time; geolocation | Cheap, offline, four languages. Geolocation would need coordinates for every office, which the directory does not have. |
| Police | One national entry plus 999 and "nearest police station" | A station directory | No verified directory of stations exists; inventing one breaks the verified-only rule. |
| Discreet mode | Default on for sensitive cases, a switch to turn off | Always on; off by default | Always-on hides the app name for people who want it; off by default exposes people who forget. |
| Handoff JSON in the response | Additive field `handoff` | A new endpoint | No API Gateway change, no extra call, works through the stream and Telegram unchanged. |
| Hours | Show only verified hours, else "check before you go" | Show typical hours | A wrong opening time costs a person a trip. |

## 7. Risks

- **Directory work is the critical path.** Official pages must be found and read for JBG, JKM, JTK, JPPM, and more. If it slips, the code still
  ships and shows honest gaps, but the demo is weaker. Mitigation: a coverage target per agency, and the demo chooses cases with verified counters.
- **Stale offices.** Addresses and phone numbers change. Mitigation: `verified_on` is shown to the person and a coverage tool lists the oldest entries.
- **State words give a wrong state.** Mitigation: ambiguous text returns `None`; aliases are unique; the card names the state it used and lets the person change it.
- **Discreet mode is not secrecy.** The browser history, the Telegram chat and a screenshot can still be seen. The page and the bot say so in plain words.
- **Response size and Telegram length.** Mitigation: three counters at most, stages for the primary only, tests on the longest case.
- **Translations for zh and ta** are machine-made until reviewed (labelled).
- **Overlap with the emergency spec.** Two specs touching `finish()`, `telegram.py` and `index.html` risk merge conflicts. Mitigation: build the emergency spec's phases 1 to 3 first (open question 1).

## 8. Open questions for the team (please answer in review)

1. **Order with the emergency spec.** Build `emergency-and-ai-safety` phases 1 to 3 (data file, detector, block on every channel) first, then this spec? Recommended: yes, because H6 reuses them.
2. **Scope of v1 agencies.** Which of the 14 case keys must have a verified primary counter for the Day 2 demo? Suggest: unfair dismissal, wage claim, domestic violence, scam, arrest, consumer claim.
3. **Who does the directory research,** and by when? Each agency needs an official page read and recorded.
4. **Police.** Agree to a national entry plus "nearest police station", with no station directory?
5. **Telegram state flow.** Agree to `/office <agency> <state>` with no stored state?
6. **Safety wording.** Who approves the first-safe-step lines and the "chat stays until you delete it" line (a counsellor or lawyer, if available)?
7. **Discreet mode defaults.** On for domestic violence, child at risk, harassment and any emergency match. Add or remove cases?
8. **Learn pages.** Derive the agencies shown on each learn page from `handoff.json` (one source), or keep the hand-written list in `tools/build_learn.py`? Deriving changes generated pages, which CI checks.
9. **Hours.** Show "check before you go" when an official page gives none (this spec), or hide the hours line?
10. **Time.** What is the cut line if the Day 2 buffer is short? Suggest: P1 requirements for the six cases in question 2, everything else as honest gaps.

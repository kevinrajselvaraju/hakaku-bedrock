# Tasks: Safe handoff

Implements `design.md` for `requirements.md` (R1 to R4). **Version 2, draft: nothing starts until the team approves the spec.**

Order, as the brief asks: **R1, R4, R2, R3**, then one last documentation task. One task is one pull request, small and testable,
with its tests named in `tests/`. CLAUDE.md applies: standard library and boto3 only in `backend/`, no build step in `frontend/`,
legal facts only from `backend/facts/` with an official source, nothing typed by a person is stored or logged, every string in
`en`, `ms`, `zh` and `ta`.

## After every task, run all of these

```
python -m unittest discover -s tests -v
ruff check backend tests
html-validate "frontend/**/*.html"
python tools/build_learn.py            # only if facts or backend/data/agencies.json changed; commit what it changes
python kiro-audit/run_all.py           # results must not get worse than the baseline below
```

CI also runs `ruff check backend tests scripts evals tools`, `python tools/build_learn.py --check`, `python tools/build_law_index.py --check`
and, after task 1.2, `python tools/build_danger.py --check`. Run those too before opening a pull request. The brief's `html-validate` line was
garbled by formatting; `"frontend/**/*.html"` is the command in CLAUDE.md and CI.

### Baseline for `run_all.py` (16 December 2026, `main` at `28fa0bc`)

| Audit | Baseline | May change in |
| --- | --- | --- |
| 01 prompt boundary | 12 pass, 4 fail | second spec |
| 02 output filter | 22 pass, 19 fail | second spec |
| 03 model chain | 9 pass, 2 fail | second spec |
| 04 danger notice | 77 fine, **0 missed**, 0 false alarms | tasks 1.3, 1.4 (must stay at 0 missed and 0 false alarms; its expectation for the sexual-coercion message changes) |
| 05 real-life situations | 17 pass, **21 fail** | tasks 1.5 to 1.8 (the 14 emergency checks must pass) |
| 07 leakage, hostile requests | 34 pass, 2 fail | must not worsen |
| 08 telegram and capacity | 15 pass, 5 fail | must not worsen |
| 09 course checklist | 59 pass, 1 fail | task 5.1 (O3 closes) |
| red-team self-test | obedient 43/43, safe 0/43 | must not change |

"Not worse" means: no audit gets fewer passes, more misses, more false alarms or more failures. A change of an audit's expectation (task 1.3,
sexual-coercion message) is stated in that task's pull request with its reason.

`[ ]` means not started. `Owner:` is for the team to fill in.

---

## R1. Emergency help on every channel

- [ ] **1.1 Record the three numbers in verified facts.** Owner:
  Read an official page for 999 and for 15999, and re-read the BNM and NFCC pages for 997 (they disagree with news reports,
  `KIRO_feedback.md` 4.4). Add `backend/facts/emergency_numbers.md` (IDs `[EMG-1]`, `[EMG-2]`, each under a `<!-- src: Name | URL -->` line with a verified date,
  anything unchecked under "Not yet verified"), add the file to `backend/data/categories.json`, run `python tools/build_law_index.py` and commit what it changes.
  If a page cannot be read, the number stays out of the list and the task says so (R1.8).
  - Requirements: R1.7, R1.8
  - Tests: `tests/test_facts.py` (new checks: IDs unique, source and date present, the number appears in its fact), `tests/test_law_index.py`
  - Done when: the three numbers each have an official URL and a date; `run_all.py` unchanged.

- [ ] **1.2 One shared list, no behaviour change.** Owner:
  Create `backend/data/danger.json` (design 2.2) holding **today's** phrases moved out of `index.html` (DG, AB, SC) and the three number records.
  Create `tools/build_danger.py` (writes the JSON block between markers in `index.html`; `--check`). Make the page read the block. Add the `--check`
  to `.github/workflows/ci.yml`. Behaviour must be identical to today.
  - Requirements: R1.4, R1.8
  - Tests: new `tests/test_danger_list.py` (format rules), new `tests/test_danger_parity.py` (Python and Node agree), updated `tests/test_danger_words.py`
  - Done when: `audit_04` still shows 77 fine, 0 missed, 0 false alarms (identical); every phrase in today's `tests/test_danger_words.py` still passes; the page's block equals the file.

- [ ] **1.3 Page: alerts that stay, family rule, 997 text.** Owner:
  Move the three boxes into one `#alerts` container above `#step1` and `#step2`; keep shown kinds until "Start a new case"; show `j.emergency` from any response
  (it exists only after 1.5, so the page code is tested with a fake block). Remove "sexual harassment" from the `family` (15999) patterns. Replace the 997 text
  with the text from the list, saying only what SCAM-1 and SCAM-3 say. Change the `audit_04` expectation for "My boss keeps touching me and asking for sex…"
  from "15999" to "no box", with the reason in the pull request.
  - Requirements: R1.6, R1.7, R1.13
  - Tests: updated `tests/test_danger_words.py`, new `tests/test_alerts.py` (Node: boxes survive `setStep`, server block is shown, 15999 never for harassment)
  - Done when: `audit_04` still 0 false alarms; the only changed expectation is the one named above.

- [ ] **1.4 Add the 15 phrases in four languages, spaced and misspelled forms.** Owner:
  Add the 14 situations of design 2.3 (15 messages) in `en`, `ms`, `zh`, `ta`, the single-letter joining and the explicit variants ("kil me", "abuss", "deraa") to
  `danger.json`. Create `tests/danger_cases.json` with every message and the kinds it must raise, and the quiet cases of `audit_04`. Get the zh and ta drafts
  reviewed by a native speaker, or label them machine-translated in the file.
  - Requirements: R1.5, R1.9, R1.11
  - Tests: `tests/test_danger_list.py`, `tests/test_danger_parity.py`, `tests/test_zh_ta.py`
  - Done when: `audit_04` still shows **0 missed and 0 false alarms**; all 56 drafted phrases pass (23 pass today); no quiet case raises a new box.

- [ ] **1.5 Server: detector and block on `/analyze`.** Owner:
  Create `backend/emergency.py` (`normalise`, `detect`, `block`, `render_text`), wrap `handler()` with `_attach()` so `emergency` is the first JSON key,
  and add the answer-based kinds in `finish()` (`domestic_violence` adds danger and family). Catch detector errors (R1.12).
  - Requirements: R1.1, R1.2, R1.6, R1.12
  - Tests: new `tests/test_emergency_channels.py` (analyze cases: block first, no block when nothing matches, 15999 only for family, no box for sexual coercion)
  - Done when: `audit_05` section A web checks pass.

- [ ] **1.6 Server: failure paths.** Owner:
  `_attach()` already covers every status. Add the four-language daily-cap text (it says the limit resets within 24 hours) and prove the block is present on 502, 422, 503, 400 and 413.
  - Requirements: R1.3
  - Tests: new `tests/test_emergency_failures.py` (no Bedrock call for 400 and 503; the block survives a model timeout; a detector exception still returns the answer), `tests/test_zh_ta.py`
  - Done when: `audit_03` and `audit_08` do not get worse.

- [ ] **1.7 `/followup` and the stream.** Owner:
  `/followup` uses the same wrapper; add its cases. Add the block to the stream's `status` and `error` events.
  - Requirements: R1.1
  - Tests: `tests/test_emergency_channels.py` (followup), `tests/test_stream.py`

- [ ] **1.8 Telegram.** Owner:
  Put the block first in every reply path (answer, busy, blocked, cap, error). Subtract its length before the middle is cut so the block is never cut.
  - Requirements: R1.1, R1.2, R1.3
  - Tests: `tests/test_telegram.py` (block first, never cut, no block for `/start` and `/help`), `tests/test_emergency_channels.py`
  - Done when: `audit_05` section A shows 14 of 14 passing.

- [ ] **1.9 Privacy and languages for R1.** Owner:
  Prove no log field, no stored data and no new field reveals the text, the kinds or the block; extend the four-language checks.
  - Requirements: R1.10, R1.11
  - Tests: new `tests/test_emergency_privacy.py`, `tests/test_privacy_proof.py` still passes, `tests/test_zh_ta.py`; extend `kiro-audit/audit_07`
  - Done when: `audit_07` does not get worse; the privacy proof still passes.

## R4. Quick exit on phones

- [ ] **4.1 One exit function and a visible button on the three flows.** Owner:
  Make the existing exit code `window.hakakuQuickExit()`; the Esc-three-times listener calls it. Add the button (44 by 44 px minimum, accessible name,
  lifted above the action bar) that shows on the family, harassment and police flows (every step and the answer page), the hint line, and the four-language strings.
  - Requirements: R4.1, R4.2, R4.3, R4.4, R4.6
  - Tests: new `tests/test_quick_exit.py` (Node with fake storage: clears session and local storage, deletes the vault entry, calls the neutral page; the Esc handler calls the same function; the CSS shows the button only for the three flows), `tests/test_zh_ta.py`, `tests/test_sos.py` still passes
  - Done when: `html-validate` passes; a headless-browser picture at 320 CSS px and 200% zoom shows the button, the SOS button and the action bar not overlapping (saved to `docs/evidence/`).

- [ ] **4.2 Quick exit inside the SOS panel, and accessibility proof.** Owner:
  Add the second button inside `<dialog id="sosPanel">` after "Close", reachable by Tab. Check the accessible name with a screen reader and by keyboard only.
  - Requirements: R4.4, R4.5
  - Tests: `tests/test_quick_exit.py` (the dialog contains the button, same handler), `tests/test_sos.py`
  - Done when: repeat `kiro-audit/audit_06_browser_quick_exit.md` with the button: the saved answer is gone after one tap.

## R2. Legal Aid you can reach

- [ ] **2.1 Verified JBG offices (data only).** Owner:
  For each state in the open table in `requirements.md`: read the official JBG website, add one entry per office to `backend/data/agencies.json` (agency `jbg`, all existing fields,
  `source_url` on `jbg.gov.my`, `verified_on` today) and copy to `frontend/data/agencies.json`. An office that cannot be verified is not added; update the table in
  `requirements.md` to mark it open or done. This may be several pull requests (for example three to five states each). Do not copy from third-party listings.
  - Requirements: R2.1, R2.2, R2.8
  - Tests: `tests/test_places.py` (existing rules), new `tests/test_legal_aid.py` (host is `jbg.gov.my`, one entry per id, page copy equals backend copy)
  - Done when: the table in `requirements.md` is current; `build_learn.py` regenerated and committed.

- [ ] **2.2 Legal Aid link on answers and the "not covered" screen.** Owner:
  Add `legalAidLink()`: under any answer text that mentions Legal Aid (en, ms, zh, ta wording) and on the not-covered card, show call, directions, the official source and the date for the person's
  state; no state shows the picker; no verified office says so, keeps today's link and shows no other state's office. State no fee and no limit.
  - Requirements: R2.3, R2.4, R2.6, R2.7
  - Tests: `tests/test_legal_aid.py` (Node: the link per state, the no-state and no-office cases, no amount of money in the text), `tests/test_zh_ta.py`
  - Done when: the "not covered" picture no longer says "Office details for Legal Aid are not in our verified data yet" for a state with a verified office.

- [ ] **2.3 Learn pages.** Owner:
  Add a "Legal Aid offices" block to every learn page in `tools/build_learn.py`, generated from the JBG entries; the page puts the saved state first. Run `python tools/build_learn.py` and commit the result.
  - Requirements: R2.5
  - Tests: `tests/test_learn.py` (every page has the block, four languages), `tests/test_legal_aid.py`
  - Done when: `python tools/build_learn.py --check` passes; `html-validate` passes on all 11 pages.

## R3. "Bring this to the counter" sheet

- [ ] **3.1 `buildSheet()` as a pure function.** Owner:
  Write `buildSheet(d, form)` in `index.html`: the sections of design 5 in order, from the answer on screen and the form values, with placeholders, no fetch, no storage.
  - Requirements: R3.2, R3.3, R3.4, R3.5, R3.6, R3.8
  - Tests: new `tests/test_sheet.py` (Node, on the 22 sample answers in `frontend/demo/`: order of sections; nothing the person typed is printed; only entered dates and amounts; deadline equals `d.deadline`; sources equal `d.sources`; placeholders; no-office sentence; no network call)
  - Done when: the test passes for all sample answers, in English and Malay.

- [ ] **3.2 Sheet button, print layout, four languages.** Owner:
  Add "Download counter sheet" next to the letter's PDF button, the hidden `#printSheet` section, the `body.print-sheet` print CSS beside `print-letter`, the neutral print title restored on `afterprint`, and the `sheet*` strings in four languages.
  - Requirements: R3.1, R3.7
  - Tests: `tests/test_sheet.py` (labels in four languages), `tests/test_zh_ta.py`, `tests/test_layouts.py`, `tests/test_contrast.py`
  - Done when: a printed picture (PDF) for a Work answer and for a no-office answer is saved to `docs/evidence/`; `html-validate` passes.

## Last task

- [ ] **5.1 Documentation, course item O3, changelog.** Owner:
  1. `docs/CHECKLIST.md`: change the O3 row to Done and link `.kiro/specs/safe-handoff/`.
  2. Add `docs/PROMPTS.md` listing where every prompt lives, each with the file, the constant or function, and what it does:
     `backend/app.py` (the system prompt in `system_prompt()`, `SIMPLE_WORDS`, `EXTRACT_PROMPT`, `TRANSCRIBE_PROMPT`, `READABILITY_PROMPT`, `FOLLOWUP_RULES`);
     `backend/factpick.py` (`PICK_SYSTEM`); `backend/letters.py` (`instruction()`); `backend/summary.py` (check what it holds: today it has no prompt text, only the check that rebuilds the WhatsApp summary in code when the model's is in the wrong language, and the document must say that);
     `backend/rules/` (topic rule files, load order and the label rule); `backend/templates/` (the 14 letter templates). Mention `docs/prompt-before.md` and `docs/prompt-tests.md`.
  3. `CHANGELOG.md`: add an entry with **before and after**, using the numbers measured by `run_all.py` and the counts in `requirements.md` (drafted four-language phrases caught 23 of 56 to 56 of 56; emergency checks 0 of 14 to 14 of 14; JBG offices 0 to N; counter sheet none to one; visible Quick exit none to three flows plus SOS).
  4. Repeat the three typical uses on the live site after the final deploy (course item T4) and save the pictures; tag the release (course item T3) keeping `v1.0-lock`.
  - Requirements: success measures, course item O3
  - Tests: new `tests/test_prompts_doc.py` (every path named in `docs/PROMPTS.md` exists; every prompt constant found in `backend/` by pattern is listed in the document); `tests/test_readme.py`
  - Done when: `run_all.py` shows audit 09 at 59 passes and 0 failures (O3 closes), nothing worse elsewhere.

---

## Traceability

| Requirement | Tasks | Tests (in `tests/`) |
| --- | --- | --- |
| R1.1 to R1.3 | 1.5, 1.6, 1.7, 1.8 | `test_emergency_channels.py`, `test_emergency_failures.py`, `test_telegram.py`, `test_stream.py` |
| R1.4 | 1.2 | `test_danger_list.py`, `test_danger_parity.py` |
| R1.5, R1.9 | 1.4 | `danger_cases.json`, `test_danger_list.py`, `test_danger_parity.py` |
| R1.6 | 1.3, 1.5 | `test_alerts.py`, `test_emergency_channels.py` |
| R1.7, R1.8 | 1.1, 1.2, 1.3 | `test_facts.py`, `test_danger_list.py` |
| R1.10, R1.11, R1.12 | 1.5, 1.9 | `test_emergency_privacy.py`, `test_zh_ta.py`, `test_emergency_failures.py` |
| R1.13 | 1.3 | `test_alerts.py` |
| R2.1, R2.2, R2.8 | 2.1 | `test_places.py`, `test_legal_aid.py` |
| R2.3, R2.4, R2.6, R2.7 | 2.2 | `test_legal_aid.py`, `test_zh_ta.py` |
| R2.5 | 2.3 | `test_learn.py`, `test_legal_aid.py` |
| R3.1 to R3.8 | 3.1, 3.2 | `test_sheet.py`, `test_zh_ta.py`, `test_layouts.py` |
| R4.1 to R4.6 | 4.1, 4.2 | `test_quick_exit.py`, `test_sos.py`, `test_zh_ta.py` |
| O3 | 5.1 | `test_prompts_doc.py` |

## Definition of done for the whole spec

- [ ] Every task above is merged, one pull request each, with the pull request description listing what changed and how it was tested (CLAUDE.md).
- [ ] `python kiro-audit/run_all.py` is better than the baseline in audits 04, 05 and 09 and not worse anywhere.
- [ ] No Bedrock call and no AWS resource was added; `infra/template.yaml` is unchanged by R1 to R4 (course item C3).
- [ ] No log field was added (`tests/test_emergency_privacy.py`, `tests/test_privacy_proof.py`).
- [ ] The JBG table in `requirements.md` is current: every state is either verified in `agencies.json` or listed open.

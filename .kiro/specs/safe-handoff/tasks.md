# Tasks: Safe handoff

Implements `design.md` for `requirements.md`. **Status: draft. Nothing here starts until the team approves the spec.** One task per
pull request where possible, small commits (CLAUDE.md). Before each commit run
`python -m unittest discover -s tests -v`, `ruff check backend tests scripts evals tools`, `html-validate "frontend/**/*.html"`,
`python tools/build_learn.py --check` and `python tools/build_law_index.py --check`.

Tags: **[P1]** needed for the Day 2 demo, **[P2]** if time allows, **[P3]** later. `Owner:` is left blank for the team to assign.
`[ ]` means not started.

## Phase 0: decisions and prerequisites (no code)

- [ ] 0.1 Team answers the ten open questions at the end of `design.md` and writes the answers there. **[P1]** Owner:
- [ ] 0.2 Decide the order with `emergency-and-ai-safety`. Recommended: build its phases 1 to 3 first (data file, detector, block on every channel), then start Phase 2 below. **[P1]** Owner:
- [ ] 0.3 Choose the six case keys that must have a verified primary counter for the demo (suggested: `unfair_dismissal`, `wage_claim`, `domestic_violence`, `scam`, `arrest`, `consumer_claim`). **[P1]** Owner:
- [ ] 0.4 Assign each agency's directory research to a person (Phase 1). **[P1]** Owner:
- [ ] 0.5 Agree who approves the safety wording (`first_safe_step`, the discreet-mode lines, the gap lines). **[P1]** Owner:

## Phase 1: verified data (the critical path)

Rule for every task here: read the **official** page, record `source_url` and `verified_on`, write anything unchecked in the gap list.
Do not bypass a certificate warning; verify another way (`backend/facts/README.md`). Do not copy a number from memory or a news site.

- [ ] 1.1 Create `tools/handoff_coverage.py` that prints, for each case key and each of the 16 states: the primary counter, whether an office is verified, the `verified_on` age, and the documented gaps. `--check` fails on a case key with no counter, no fallback and no gap. Write it first so progress is visible. **[P1]** (H4.5)
- [ ] 1.2 **Legal Aid (JBG):** find the official office list, add every state office to `backend/data/agencies.json` as agency `jbg`, with hours only where the page gives them. **[P1]** (H4.2)
- [ ] 1.3 **JKM:** add `hours` where an official page gives them; check each of the 16 offices still matches its page. **[P1]**
- [ ] 1.4 **JTK:** find the official offices for Sabah, Putrajaya and Labuan, or record "no office". **[P1 for Sabah, P2 for the others]** (H4.2)
- [ ] 1.5 **JPPM:** same for Putrajaya and Labuan. **[P2]**
- [ ] 1.6 **PDRM and 997:** add national entries (`state: "National"`) with the official page and what it states. No station directory. **[P1]** (design decision, open question 4)
- [ ] 1.7 **Tribunal for Anti-Sexual Harassment:** find where a complaint is lodged (the facts say the counters are "not verified"). If none is found, record the gap. **[P2]**
- [ ] 1.8 **Land Office / District Office** for Sabah and Sarawak native-rights cases: find what an official page states; otherwise a gap. **[P2]**
- [ ] 1.9 Add the new processes to `backend/data/processes.json` (`domestic_violence`, `child_at_risk`, `scam`, `arrest`, `harassment`, `land_native_rights`) and an agency for `deposit_dispute`. Every stage needs four-language names and a `source_url`. Use only what a verified fact in `backend/facts/` supports (for example `DV-4`, `SCAM-1`, `POL-2`, `SH-15`, `LAD-4`). **[P1 for the six demo cases, P2 for the rest]**
- [ ] 1.10 Add `scam`, `harassment`, `child_at_risk` and `land_native_rights` lists to `backend/data/checklists.json`, four languages each. **[P1 for scam, P2 for the rest]**
- [ ] 1.11 Create `backend/data/handoff.json` (design 2.1): the 16 states with aliases, the `map` rules, `child_words`, the 14 cases with counters, `first_safe_step`, `bring`, `sources`. Copy to `frontend/data/handoff.json`. **[P1]**
- [ ] 1.12 Write `tests/test_handoff_data.py` and extend `tests/test_places.py` (design section 5): schema, references resolve, no state alias in two states, four languages present, page copy equals backend copy. **[P1]**
- [ ] 1.13 Run `python tools/build_learn.py` and commit the regenerated `frontend/learn/*.html` (CI checks it). If question 8 is "derive from `handoff.json`", change `AREAS` in `tools/build_learn.py` in the same commit. **[P1]**

## Phase 2: the builder (backend, no AWS change)

- [ ] 2.1 Create `backend/handoff.py` with `find_state`, `case_keys`, `office_for`, `build`, `render_text`, `office_reply`, `coverage` (design 2.2). Standard library only. **[P1]** (H1.1, H2, H3, H5, H8)
  - [ ] 2.1.1 `find_state`: form value first, then aliases in the text (en, ms, zh, ta), whole-word match, ambiguous gives `None`.
  - [ ] 2.1.2 `case_keys`: apply the `map` rules, sort by `rank`, keep at most three, fall back to `other`.
  - [ ] 2.1.3 `build`: counters with office, gap, stages (primary only), bring list, deadline copied from the answer, `if_not_working`, `share_text`, `discreet_default`.
  - [ ] 2.1.4 `render_text(h, lang, discreet)`: plain text, four languages, no app name or case words when discreet.
- [ ] 2.2 Write `tests/test_handoff_build.py`: every row of the case-key table, state detection in four languages, ambiguous text, Sabah and Sarawak `outside_scope`, no invented office, the deadline equals the answer's, size under 6 KB for the longest case. **[P1]** (H2, H3, H8, H14.3)
- [ ] 2.3 Add four-language strings for the gap lines, `if_not_working`, and the labels to the backend (constants like `BUSY`). Extend `tests/test_zh_ta.py`. **[P1]** (H11)

## Phase 3: every channel

- [ ] 3.1 In `app.finish()`, add `data["handoff"] = handoff.build(...)` inside a `try`; on error log `handoff_error` with the exception type only. Accept an optional `state` field in `prepare()` validated against the 16 names. **[P1]** (H1, H3.1, H12.1)
- [ ] 3.2 In `telegram.format_reply()`, add the handoff text after the action plan; protect the emergency block, the first counter and the disclaimer when cutting. **[P1]** (H9.1, H9.3)
- [ ] 3.3 In `telegram.reply_for()`, handle `/office <agency> <state>` before the analysis path, with no Bedrock call and no stored state. **[P1]** (H3.4, H9.2, H9.4)
- [ ] 3.4 Confirm the stream (`stream_app.py`) and the offline sample answers: the stream carries `handoff` through `finish()`; add `handoff` to the 11 sample files, or confirm the page falls back to today's card (H1.3). **[P2]**
- [ ] 3.5 Write `tests/test_handoff_channels.py`: same counters and offices on `/analyze`, the stream and Telegram; `/office` makes no model call; Telegram text under 4,000 characters; the emergency block comes first; a model failure still returns the block and the national channel. **[P1]** (H1.2, H6.3, H9)
- [ ] 3.6 Extend `kiro-audit/audit_07_leakage_and_abuse.py` to prove no log line or new field contains the state or the case key. **[P1]** (H12.1)

## Phase 4: the page

- [ ] 4.1 Add the **Your next step** card above the long answer, drawn from `d.handoff` (design 2.7): emergency block, first safe step, counter, Call, Directions, File online, hours or the check-hours line, bring list, deadline, if this does not work. Tap targets at least 44 by 44 px. **[P1]** (H5, H10)
- [ ] 4.2 Change `drawWhere()` to read counters from the handoff and from `frontend/data/handoff.json` when the state changes; keep today's behaviour when `d.handoff` is missing. Send the picker value as `state` in every request. **[P1]** (H1.3, H3.1, H10.2)
- [ ] 4.3 **Handoff sheet:** a printable one-page section built on the device, using `window.print()` like the letter. **[P1]** (H5.6)
- [ ] 4.4 **Discreet mode:** switch, default on for the sensitive cases, neutral WhatsApp text (`handoff.share_text`). **[P1]** (H7.1, H7.2)
- [ ] 4.5 Discreet mode for the calendar (`SUMMARY:Appointment`, `reminder.ics`) and the PDF (`document.title` set before `window.print()` and restored on `afterprint`). **[P2]** (H7.3)
- [ ] 4.6 Add `data/handoff.json` to the service worker `SHELL` and bump the cache name. **[P1]**
- [ ] 4.7 `tests/test_handoff_discreet.py` (Node, skipped if missing): neutral text has no "HAK AKU" and no case word; neutral file names; emergency numbers still visible. **[P1]** (H7)
- [ ] 4.8 `html-validate` passes; `tests/test_sos.py`, `tests/test_danger_words.py`, `tests/test_contrast.py` and `tests/test_layouts.py` pass or are updated with a reason. **[P1]** (H14.4)

## Phase 5: proof and course evidence

- [ ] 5.1 Run `python tools/handoff_coverage.py` and save the matrix and the gaps to `docs/handoff-coverage.md`. **[P1]**
- [ ] 5.2 Live check on the deployed site: a Telegram conversation (answer, then `/office jbg <state>`); phone-size pictures (375 by 812) of a domestic-violence case in discreet mode, a Sabah case, and a case with an honest gap; the PDF file name; the four mentor inputs. Save to `docs/evidence/` with the address bar and the clock visible. **[P1]** (H13.1)
- [ ] 5.3 Short paper test: five people, one case each, "where do you go, what do you bring, by when?" Record only the counts, no names. **[P2]** (success measures)
- [ ] 5.4 Update `docs/CHECKLIST.md` O3 to "Done" with a link to this spec; repeat T4 on the final deploy; confirm S1 to S6, T1, T2 still hold. **[P1]** (H13.2)
- [ ] 5.5 Add the four demo moments to `docs/DEMO_SCRIPT.md`. **[P1]** (H13.3)
- [ ] 5.6 Update `README.md` (features, the new `/office` command, privacy lines) and `docs/TELEGRAM.md`. **[P1]**
- [ ] 5.7 Tag the release (for example `v1.1-handoff`) after the final live test, keeping `v1.0-lock` for rollback (course item T3). **[P1]**

## Definition of done

- [ ] All tests, `ruff`, `html-validate`, `build_learn.py --check`, `build_law_index.py --check` and `handoff_coverage.py --check` pass in CI.
- [ ] All 14 case keys have a counter or an honest gap; the six demo cases have a verified primary counter in every state where an official page shows one.
- [ ] Web, stream and Telegram return the same handoff content for the same case (test 3.5).
- [ ] No office, phone, hours or fee appears that is not in the verified data; zero such cases in `tests/test_handoff_data.py`.
- [ ] No new log field reveals the state or the case (audit 3.6).
- [ ] Every requirement H1 to H14 has a test or a saved screenshot (table below).

## Traceability

| Requirement | Tasks | Proof |
| --- | --- | --- |
| H1 | 2.1, 3.1, 3.4 | 3.5 |
| H2 | 1.11, 2.1.2 | 2.2 |
| H3 | 1.11, 2.1.1, 3.1, 3.3 | 2.2, 3.5 |
| H4 | 1.1 to 1.8 | 1.12, 5.1 |
| H5 | 1.9, 1.10, 2.1.3, 4.1, 4.3 | 2.2, 5.2 |
| H6 | 0.2, 3.1, 3.5 | 3.5 |
| H7 | 4.4, 4.5 | 4.7 |
| H8 | 2.1.3, 2.3 | 2.2 |
| H9 | 3.2, 3.3 | 3.5 |
| H10 | 4.1, 4.2 | 5.2 |
| H11 | 2.3 | `tests/test_zh_ta.py` |
| H12 | 3.1, 3.6 | 3.6 |
| H13 | 5.2, 5.4, 5.5 | 5.2, 5.4 |
| H14 | all | CI |

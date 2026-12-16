# Tasks: Rights-gap insights

Implements `design.md` for `requirements.md` (R1 to R4). **Draft: nothing starts until the team approves the spec.**

Order: log line, then query, then page, then documents. One task is one pull request, small and testable, with its tests named.
`CLAUDE.md` applies: standard library and boto3 only in `backend/`, no build step in `frontend/`, nothing a person types is stored or logged,
every string in `en`, `ms`, `zh` and `ta`, one task per pull request, never push to `main`.

## After every task, run all of these

```
python -m unittest discover -s tests -v
ruff check backend tests
html-validate "frontend/**/*.html"
python kiro-audit/run_all.py            # this spec targets no audit; none may get worse
```

CI also runs `ruff check backend tests scripts evals tools`, `python tools/build_learn.py --check` and `python tools/build_law_index.py --check`.

### Baseline for `run_all.py` (16 December 2026, `main` at `bffb392`; measure again before the first task)

01 12 pass/4 fail; 02 22/19; 03 9/2; 04 77 fine/0 missed/0 false alarms; 05 17/21; 07 34/2; 08 15/5; 09 59/1; red-team obedient 43/43, safe 0/43.
"Not worse" means no audit gets fewer passes or more failures.

`[ ]` means not started. `Owner:` is for the team to fill in.

---

- [ ] **1. The gap log line.** Owner:
  In `app.finish()`, after the `analysed` print, print `{"event": "rights_gap", "area": data["area"], "language": lang}` when `data["sources"]` is empty and the request is not the smoke test.
  - Requirements: R1.1 to R1.7, R4.1
  - Tests: `tests/test_impact.py` (`test_gap_line_holds_only_event_area_language`, `test_no_gap_line_for_cited_smoke_or_followup`, `test_gap_line_after_area_is_settled`); `tests/test_privacy_proof.py` still passes with no exemption
  - Done when: an uncited land answer prints one `rights_gap` line with area `land`; a cited answer prints none; the line holds no text even when every answer field is a marker; the `analysed` line is unchanged.

- [ ] **2. The query and the threshold.** Owner:
  In `backend/stats.py` add `MIN_GAP_COUNT = 10`, the `gaps` query, the tolerant run of that one query, and `"gaps"` in `build()` keeping only cells of 10 or more. No total, no remainder.
  - Requirements: R2.1 to R2.6
  - Tests: `tests/test_impact.py` (`test_gap_threshold`, `test_gap_query_failure_still_writes_the_rest`); the existing `TestStats` tests still pass (the `found` dictionaries in them have no `gaps` key)
  - Done when: `build()` with 9, 10 and 25 keeps only 10 and 25; the file has no total; a failed gap query still writes the other figures.

- [ ] **3. The section on `impact.html`.** Owner:
  Add the `#gapsec` section, `MIN_GAP`, `gapRows()`, the call in `draw()`, and the three text keys in four languages. Bump `sw.js` if the page is cached by name.
  - Requirements: R3.1 to R3.5
  - Tests: new `tests/test_impact_gaps_page.py` (Node: `gapRows`, `MIN_GAP` equals `MIN_GAP_COUNT`); `tests/test_zh_ta.py` (extended); `tests/test_v4.py` and `tests/test_intro.py` still pass
  - Done when: `html-validate` passes; with a `stats.json` holding `gaps: {"land": 12, "work": 4}` the page shows one bar (land) and the note in each language; with no `gaps`, or none of 10, it shows the "nothing is shown yet" line; the section title reads exactly "Questions we could not answer yet, by area" in English.

- [ ] **4. Documents and live check.** Owner:
  1. `docs/PRIVACY_PROOF.md` section 4, `frontend/privacy.html` (four languages) and `README.md`: the one-sentence change of design section 5.
  2. `CHANGELOG.md`: what was added and that it adds no stored data.
  3. Live check on the deployed site, saved to `docs/evidence/`: send one question outside the law base; confirm one `rights_gap` line in the log group holds only event, area and language; run `python tools/privacy_check.py --canary` and confirm it still passes; after the next stats run confirm `stats.json` has `gaps` and shows no cell under 10.
  - Requirements: R4.3, and a live proof of R1 and R2
  - Tests: `tests/test_privacy_wording.py`, `tests/test_readme.py`, `tests/test_privacy_proof.py`
  - Done when: the privacy check passes and the evidence file names what was checked and when.

---

## Traceability

| Requirement | Task | Tests (in `tests/`) |
| --- | --- | --- |
| R1.1 to R1.5, R1.7 | 1 | `test_impact.py` |
| R1.6 | 1 | `test_privacy_proof.py` |
| R2.1 to R2.6 | 2 | `test_impact.py` |
| R3.1 to R3.5 | 3 | `test_impact_gaps_page.py`, `test_zh_ta.py` |
| R4.1 | 1 | `test_impact.py` |
| R4.2 | 2, 3 | `test_impact.py`, `test_impact_gaps_page.py` |
| R4.3 | 4 | `test_privacy_wording.py`, `test_readme.py` |

## Definition of done for the whole spec

- [ ] Every task above is merged, one pull request each, with a description of what changed and how it was tested (CLAUDE.md).
- [ ] No log line, response or file holds user text; `test_privacy_proof.py` passes without an exemption.
- [ ] The public `stats.json` holds no area count under 10 and no total of gaps.
- [ ] `python kiro-audit/run_all.py` is not worse in any audit.
- [ ] No new resource, permission, store or Bedrock call was added.

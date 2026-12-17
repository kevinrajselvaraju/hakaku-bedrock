# Tasks: Formal letter and email

Tick a task (`- [x]`) only when it is fully done, and add the commit hash at the end of its line. One pull request each.

## After every task, run all of these

`python -m unittest discover -s tests -v`, `ruff check backend tests evals tools`, `npx --yes html-validate "frontend/**/*.html"`,
`python evals/run.py --validate`, `python kiro-audit/run_all.py` (nothing may get worse).

Baseline, 17 December 2026, `main` at `4877a98`: 843 tests OK (1 skipped); ruff clean; html-validate clean; 183, 100 and 200 cases
validate; kiro audits 01 12/4, 02 22/19, 03 9/2, 04 77/0, 05 24/14, 07 35/1, 08 15/5, 09 59/1 (passed/failed).

- [ ] **1. Wages letter, en and ms (R1, R3, R4).** New `unpaid_wages` templates from the brief, `letters.build()` filling date, reply-by, agency, documents, optional lines and numbering; update `tests/test_templates.py`; tests for structure, numbering (Malay from 2), placeholders equal in en and ms. Malay reviewed.
- [ ] **2. Law paragraph and safety (R2, R5.1, R5.2).** Built in code from cited facts, fixed fallback sentence, `sanitize()` for forbidden phrases and model-written Act names; tests.
- [ ] **3. The other six templates, en and ms (R1.4).** Structure from the brief; tests; Malay reviewed one by one.
- [ ] **4. Model side and length (R5.3, R5.4, decision 1).** Schema and rule 7 change as chosen (show before and after lines), `clean()` cap, measurement of about 20 cases before and after (ask first), keep only if average under 12 s, slowest under 20 s and pass rate not lower.
- [ ] **5. Email version and switch (R6.1, R6.2).** `to_email()` in Python and JS, Letter / Email switch, Copy copies the version shown; four-language strings.
- [ ] **6. Send by email (R6.3 to R6.8).** Form, required-placeholder gate, mailto and clipboard path, `.eml`, `letter_email` and `letter_eml` in `ACTIONS`, no network call with the address; Quick exit clears it.
- [ ] **7. zh and ta (R7.2).** Only the option the team chooses.
- [ ] **8. Print, demo samples, docs (R8).** A4 print layout, sample letters in `frontend/demo/*.json`, screenshots in `docs/changes/`, README, DEMO_SCRIPT, CHANGELOG, tick this file, close checklist O3 evidence.

## Definition of done

- [ ] Every task above is merged, one pull request each, listing what changed and how it was tested.
- [ ] `python kiro-audit/run_all.py` is not worse than the baseline anywhere.
- [ ] No new package, AWS resource or log field; no server-side email.
- [ ] Every Malay template was read by a Malay reader before merge.

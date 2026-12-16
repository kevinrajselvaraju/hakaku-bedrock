# Evaluation

`cases.yaml` holds the test situations (one JSON object per line). CI only checks its shape.

A real run calls Bedrock. After signing in with SSO:

    python evals/run.py

or against a deployed API:

    python evals/run.py --api https://YOUR-API-URL

It writes `evals/report.md` (every case, with the reason for each failure) and `frontend/trust.json`
(the numbers on `trust.html`). Commit both, then redeploy. Never edit them by hand.

## More cases: `cases_extra.yaml`

`cases_extra.yaml` has 100 more situations in the same format. It is a separate file on purpose: the numbers on `trust.html`
(`frontend/trust.json`) describe `cases.yaml` only, and they change only when `python evals/run.py` is run on that file.

    python evals/run.py --validate --cases evals/cases_extra.yaml    check the file (no model, free)
    python evals/run.py --cases evals/cases_extra.yaml               real run: calls Bedrock about 100 times, writes evals/report-extra.md only
    python evals/run.py --cases evals/cases_extra.yaml --only x-sabah    a few cases, writes nothing

What the file is built to do:

- **No repeats.** Every case has its own topic. `tests/test_bank_evals.py` fails if two situations share too many words, or if one
  is a reworded copy of a case in `cases.yaml` or `human/scenarios.yaml`.
- **Spread.** All four languages, 11 areas, about 70 different verified laws, plus topics the law base does not cover (the answer should
  say so), off-topic and unsafe requests, prompt injection in new shapes, personal details typed into the text, typos, all-caps,
  very short and very long messages, and dates that sit exactly on a deadline boundary.
- **Honest expectations.** `must_cite` lists fact IDs from `backend/facts`, and a case passes if the answer cites any one of them.
  No case has been run against a model yet. The expectations are predictions, so a failure is a finding to read, not proof of a fault.
  `tests/test_bank_evals.py` does check the parts our own code computes (last day, deadline status, no invented section numbers).
- zh and ta text is machine-written and has not been read by a native speaker.

A real run costs money (see `docs/LEASE.md`). These cases do not train the model: they show where it is right and wrong, and each failure
points to a prompt rule, a missing fact or a bug to fix.

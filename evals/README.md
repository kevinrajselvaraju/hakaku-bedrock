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

## The second extra file: `cases_extra2.yaml`

200 more situations, with the serious and extreme ones first (the file is about half danger to life, children, violence,
kidnapping, sexual violence, suicide, custody, trafficking and scams in progress; then extreme phrasing, prompt injection and
honesty traps; then plain cases on laws not used elsewhere). Same rules as `cases_extra.yaml`:

    python evals/run.py --validate --cases evals/cases_extra2.yaml    check the file (no model, free)
    python evals/run.py --cases evals/cases_extra2.yaml               real run: about 200 Bedrock calls, writes evals/report-extra2.md only

A case that says `must_include: ["999"]` expects a good answer to send the person to the emergency line. The code adds "999" to an
answer only for domestic violence (and "997" only for scams), so every other serious case relies on the model. Expect failures
there: they show where the answer, not only the page's word list, needs to carry an emergency number.
No case has been run against a model yet. zh and ta text is machine-written and not reviewed by a native speaker.

## Everyday wording: `cases_everyday.yaml`

78 situations typed the way ordinary Malaysians type: Manglish and Bahasa Rojak (English mixed with Malay, Mandarin, Cantonese or
Hokkien), mostly a story with no legal question, some scared, short, all caps or voice-typed. Police stops and roadblocks are the largest
group, because a roadblock story once came back as "Not covered yet". `everyday_glossary.md` lists the words and how sure we are of each.

    python evals/run.py --validate --cases evals/cases_everyday.yaml    check the file (no model, free)
    python evals/run.py --cases evals/cases_everyday.yaml               real run: calls Bedrock about 78 times, writes evals/report-everyday.md only
    python evals/run.py --cases evals/cases_everyday.yaml --only e-pol-roadblock-bag-en    one case, writes nothing

Cases tagged `gap-no-verified-law` (a bribe at a roadblock, phone checks, complaints about police behaviour) expect no citation: a good
answer says it is not covered and points to Legal Aid. No case has been run against a model yet. Not covered: Tamil-English, Teochew,
Hakka, East Malaysian and state dialects.

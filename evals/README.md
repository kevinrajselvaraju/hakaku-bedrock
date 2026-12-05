# Evaluation

`cases.yaml` holds the test situations (one JSON object per line). CI only checks its shape.

A real run calls Bedrock. After signing in with SSO:

    python evals/run.py

or against a deployed API:

    python evals/run.py --api https://YOUR-API-URL

It writes `evals/report.md` (every case, with the reason for each failure) and `frontend/trust.json`
(the numbers on `trust.html`). Commit both, then redeploy. Never edit them by hand.

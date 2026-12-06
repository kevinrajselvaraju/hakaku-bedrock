# Publishing real evaluation numbers

`frontend/trust.html` shows the pass rate, citation rate and latency from `frontend/trust.json`.
That file is written only by a real run of `evals/run.py` (never typed by hand), and the page
shows "no run yet" while the file is missing.

## Command

Against the deployed API (needs no AWS credentials on your machine, but it does call Amazon Bedrock
once per case, so it costs money: see `docs/LEASE.md` before you run it):

    python evals/run.py --api https://x4s151v8b5.execute-api.ap-southeast-5.amazonaws.com/prod

Against the local handler (needs SSO credentials):

    python evals/run.py

`python evals/run.py --validate` only checks `evals/cases.yaml` and is what CI runs.

## What it writes

- `evals/report.md`: one row per case.
- `frontend/trust.json`: `run_date`, `cases`, `pass_rate`, `citation_rate`, `avg_latency_ms`, `model`, `source`.

Nothing is written if the first call cannot reach the model, or with `--only` (a partial run).
Commit `trust.json` only from a real run, then deploy so the site picks it up.

## Impact page

`impact.html` reads `stats.json`, which the daily stats function writes. `deploy.ps1` and `deploy.sh`
invoke that function once after each deploy, so the file exists from the first deploy. Until then the page shows
"Counting started on <date>", using the stack creation date written into the generated `config.js`.

# Streamed answers (optional, off by default)

`./deploy.ps1 -Streaming` adds a second Lambda with a function URL (`RESPONSE_STREAM`) and tells the page to use it.
`./deploy.ps1` without the switch removes it again; the page then uses `POST /analyze` only.

**Why Python behind the AWS Lambda Web Adapter layer:** the Python runtime cannot stream by itself. The adapter lets the
function reuse `app.py` and `deadlines.py` unchanged, so there is no Node copy of the prompt, validation or deadline rules.

**Trade-off to accept before turning it on:** a function URL is public and has no API Gateway throttling. CORS only stops
other websites in a browser, not scripts. The only limit is `StreamConcurrency` (default 2 at once).

**Not verified yet**
- No deployment has been tried. Check that the adapter layer ARN exists in ap-southeast-5 (override with the
  `WebAdapterLayerArn` parameter if not).
- Deploy fails if the account's Lambda concurrency limit is too low to reserve any.
- Time to first sentence on 4G.

The start script is `backend/run.bat` on purpose: it is a shell script, named so that packaging on Windows keeps it executable.

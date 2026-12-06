# HAK AKU – Know Your Rights in Malaysia

[![CI](https://github.com/kevinrajselvaraju/hakaku-bedrock/actions/workflows/ci.yml/badge.svg)](https://github.com/kevinrajselvaraju/hakaku-bedrock/actions/workflows/ci.yml)

Team Spark Surge, UTHM · AWS CendekiAwan 2026 · GovTech & Social Impact

**Live:** https://d19uik703m3ers.cloudfront.net

Type what happened. Get your rights, a deadline countdown, the right agency, a draft letter and a WhatsApp summary, in English, Bahasa Malaysia, Chinese or Tamil. No account, nothing stored. Legal information only, not legal advice.

**Three promises the code keeps**
1. **Only verified law.** Every fact comes from official text (Acts, ministries, tribunals) and carries a source link. Anything not yet checked is kept out of answers.
2. **Deadlines are computed, never guessed.** Dates come from plain code, not from the AI.
3. **Honest about gaps.** If a topic is not covered, the app says so and points to Legal Aid (Jabatan Bantuan Guaman).

## Automated tests

![Map of the automated tests: one box per area, one square per test](docs/tests-map.svg)

Regenerate with `python scripts/tests_map.py`. It runs the tests, so a red square means a real failure.

## How much law it knows

![Map of verified legal facts by topic, with unverified and uncovered topics](docs/law-map.svg)

Green facts are used in answers. Gold points were found but are **not** used until checked against the official text. Red topics are not covered yet. Regenerate with `python scripts/law_map.py`.

## Features

- **Check my situation:** guided questions, then rights with sources, a deadline, an action plan, the agency, documents to bring, a draft letter and a WhatsApp summary. One round of clarifying questions and follow-up questions.
- **Ease of use:** four interface languages (Chinese and Tamil still need review by a native speaker), plain-words mode, bigger text, voice typing and read aloud where the browser supports them.
- **Photo, PDF or Word file:** reads the words, dates and amounts, for you to check and edit instead of typing.
- **Where to go:** verified office details by state, process stages and calendar reminders.
- **Learn pages:** one page per topic, built from the verified facts (`frontend/learn/`).
- **Telegram bot:** optional, in four languages (`/bm`, `/zh`, `/ta`, `/en`), see `docs/TELEGRAM.md`.
- **Offline demo:** recorded sample answers for the 11 examples in English and Malay, shown with a badge when the service cannot answer (see `docs/LEASE.md`).
- **Trust and privacy pages,** and an anonymous usage count page.
- **Installable** web app with a cached shell for weak signal.

![Map of every feature and how far it got](docs/features-map.svg)

Statuses are kept by hand in `scripts/features_map.py`. Regenerate with `python scripts/features_map.py`.

## Architecture
```mermaid
flowchart LR
  U[Browser or phone] --> CF[CloudFront]
  CF --> S3[(Private S3: site)]
  U --> API[API Gateway, throttled]
  TG[Telegram, optional] --> API
  API --> L[AWS Lambda, Python 3.12]
  L --> B[Amazon Bedrock: Claude Haiku 4.5, fallback Nova 2 Lite]
  L --- F[Verified facts and deadline code]
```
Deployed in `ap-southeast-5` (Malaysia). The models are `global.` inference profiles, so processing may happen outside Malaysia.

- `backend/app.py` – Lambda handler, prompt, structured tool output, validation, privacy-safe logging
- `backend/deadlines.py` – deadlines are computed in plain code, not by the AI
- `backend/stream_app.py` – optional streamed answers, off unless you deploy with `-Streaming` (`--streaming`) (see `docs/STREAMING.md`)
- `backend/facts/` – verified Malaysian legal facts, one file per topic, each with an ID and a source link (see `backend/facts/README.md`)
- `backend/factsload.py` – loads only the verified parts and builds the citation index
- `frontend/index.html` – mobile-first UI in four languages, installable app
- `infra/template.yaml` – AWS SAM template (everything in one file)
- `tests/` – unit tests for deadlines, facts, citations and the maps
- `scripts/` – draws the three maps above
- `deploy.ps1`, `deploy.sh` – package + deploy + upload site, to staging or prod
- `tools/smoke.py` – checks a deployed API

## How verification works
1. A fact is added only after its official text (Act, ministry or tribunal page) has been read. It gets an ID, the source link and the date.
2. Anything unconfirmed goes under "Not yet verified" and is removed before the model sees it.
3. Answers cite fact IDs, and the app shows each source. Points with no source are marked as such. The model also receives an older summary without source links (`backend/facts_box.md`).
4. Deadlines come from `backend/deadlines.py`.

No lawyer has reviewed the facts.

## Evaluation score
**No score yet.** `evals/cases.yaml` holds the test situations, but a real run needs Amazon Bedrock and none has been published. Run `python evals/run.py --api https://YOUR-STAGING-API-URL`, then commit `evals/report.md` and `frontend/trust.json` (see `evals/README.md`).

## Submission
`docs/SUBMISSION.md` is the one-page summary and `docs/DEMO_SCRIPT.md` is the 3-minute demo script. Re-count the figures in them before you submit.

## Team
Team Spark Surge, Universiti Tun Hussein Onn Malaysia (UTHM).

## Disclaimer
HAK AKU gives legal information only, not legal advice. It is not a lawyer and not an official government service. The AI can be wrong and laws change, so check the source and get advice, for example from Jabatan Bantuan Guaman, before you act.

## Run the tests
```
python -m unittest discover -s tests -v
```

Every pull request also runs these tests, a Python compile check and lint (ruff), an HTML validity check and a secrets scan (gitleaks) (see `.github/workflows/ci.yml`).

## Adding law safely
1. Read the official text. News and law-firm blogs are only leads.
2. Add the fact to the right file in `backend/facts/` with an ID, the source URL and the date you verified it.
3. Put anything unchecked under `## Not yet verified (do NOT use in answers)`.
4. Add a test, then run `python scripts/law_map.py` to refresh the map.

## Deploy (AWS Sandbox)
1. Get an active lease on aws-sandbox.eliteacademy.id and sign in with your SSO login. **Never create IAM users or access keys. Never commit credentials.**
2. Get short-lived SSO credentials into your shell. You also need the AWS CLI and Python.
3. **Deploy to staging** (stack `hakaku-staging`, with its own site and API):
   - Windows: `./deploy.ps1 -Stage staging`
   - macOS or Linux: `./deploy.sh --stage staging`
4. **Check staging.** The deploy script runs the smoke test at the end and fails if it fails. Then run the evaluation against the staging API address it printed, and read `evals/report.md`:
   - `python evals/run.py --api https://YOUR-STAGING-API-URL`
5. **Deploy to production** (stack `hakaku`) only after both look right:
   - Windows: `./deploy.ps1 -Stage prod`
   - macOS or Linux: `./deploy.sh --stage prod`

Without a stage the scripts deploy to staging. `frontend/config.js` is generated by the script and is not committed. The smoke test can be run again at any time with `python tools/smoke.py https://YOUR-API-URL`. After the lease expires, get a new lease and deploy again (about 20–30 min per stage).

Staging is a second copy of everything, including the AWS WAF monthly charge. Add `-NoWaf` (`--no-waf`) to staging to avoid it, and delete the stack when you no longer need it.

### Optional custom domain
1. In AWS Certificate Manager in **us-east-1** (CloudFront requires that region), request a certificate for your domain and validate it.
2. In `infra/template.yaml`, uncomment the `DomainName` and `CertificateArn` parameters and the lines marked "custom domain", and change the `SiteUrl` output as its comment says.
3. Add `DomainName=...` and `CertificateArn=...` to the parameter list in the deploy script you use.
4. Point your DNS record for the domain at the CloudFront domain name.

## API
- `POST /analyze` – body: `situation`, `language` (en/ms/zh/ta), `area`, `when`, `exact_date`. Returns rights (each with a cited fact ID), deadline, plan, letter, WhatsApp summary.
- `POST /feedback` – body: `helpful` (true/false), `area`. Logs only those two values. No user text is ever stored.
- `GET /health` – `{"ok": true}`.

## Counting feedback
In CloudWatch Logs Insights, on the Lambda log group, run:
```
fields @timestamp | filter event = "feedback" | stats count() by helpful
```

## Team workflow
- Work on a branch, open a pull request, one reviewer approves, then merge to `main` and delete the branch.
- Keep this repo **private** until the programme ends. No keys, passwords or personal data in the repo, video or deck.

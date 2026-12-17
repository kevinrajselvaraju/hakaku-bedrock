<p align="center"><img src="docs/banner.svg" alt="HAK AKU: know your rights in Malaysia" width="100%"></p>

<p align="center">
<a href="https://github.com/kevinrajselvaraju/hakaku-bedrock/actions/workflows/ci.yml"><img src="https://github.com/kevinrajselvaraju/hakaku-bedrock/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
<img src="https://img.shields.io/badge/AWS-Bedrock-FF9900?logo=amazonaws&logoColor=white" alt="Amazon Bedrock">
<img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Python 3.12">
<img src="https://img.shields.io/badge/serverless-Lambda%20%2B%20CloudFront-232F3E" alt="Serverless">
<img src="https://img.shields.io/badge/languages-EN%20%C2%B7%20BM%20%C2%B7%20%E4%B8%AD%E6%96%87%20%C2%B7%20%E0%AE%A4%E0%AE%AE%E0%AE%BF%E0%AE%B4%E0%AF%8D-E8C44A" alt="Four languages">
<img src="https://img.shields.io/badge/legal%20information-not%20legal%20advice-lightgrey" alt="Not legal advice">
</p>

# HAK AKU – Know Your Rights in Malaysia

Team Spark Surge, UTHM · AWS CendekiAwan 2026 · GovTech & Social Impact

**Live demo: https://d19uik703m3ers.cloudfront.net**

| For judges | |
| --- | --- |
| **What changed since 7 December**, with before and after pictures | [CHANGELOG.md](CHANGELOG.md) |
| Best-practice checklist with evidence | [docs/CHECKLIST.md](docs/CHECKLIST.md) |
| 3-minute demo | [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) |
| Why this model | [docs/model-choice.md](docs/model-choice.md) |
| Privacy proof, with a dated history | [docs/PRIVACY_PROOF.md](docs/PRIVACY_PROOF.md) |
| Test results and every evaluation failure | [docs/evidence/test-results.md](docs/evidence/test-results.md), [evals/report.md](evals/report.md) |
| Specs for the next improvements (Kiro) | [.kiro/specs](.kiro/specs) |

**What makes it different**
- **Deadlines computed by code**, never by the AI, with a countdown.
- **Every right cites a verified source**, and unknown citations are dropped in code.
- **Keeps answering if a model fails:** Claude Haiku 5.5, then Amazon Nova 2 Lite, then GPT-6 Luna.
- **SOS button:** call 999, or send your location by WhatsApp or email. Nothing is sent to our server.
- **Emergency numbers first:** if your words mention danger, abuse or a scam, the answer opens with a red "Call first" block: the number (999, 15999 or 997) and what to say on the call. Nothing shows while you type.
- **Four languages**, and the answer follows the language you choose, even after it is shown. Photo, PDF or Word reading, and about US$0.003 a question.
- **A clear waiting screen** with four stages, a progress bar and a Cancel button, so nobody wonders whether it froze.
- **Tested in the open:** 183 evaluation cases on the real AI (179 passed, every failure explained), 300 harder extra cases (227 passed, not all failures reviewed yet), 112 human scenarios and 1,208 automated tests.

![Home page on a phone](docs/screenshots/home-375.png)
![Home page on a desktop](docs/screenshots/home-1440.png)

| Laws we cover (phone) | Laws we cover (desktop) |
| --- | --- |
| ![Laws page on a phone](docs/screenshots/laws-375.png) | ![Laws page on a desktop](docs/screenshots/laws-1440.png) |

| Answer for the Work example (phone) | Answer for the Work example (desktop) |
| --- | --- |
| ![Answer with the deadline countdown on a phone](docs/screenshots/answer-375.png) | ![Answer with the deadline countdown on a desktop](docs/screenshots/answer-1440.png) |

Screenshots are made on localhost with `python tools/screenshots.py` (see `tools/screenshots.md`). The answer shows the recorded sample for the Work example.

## Contents
- [What it does](#what-it-does)
- [Demo](#demo)
- [Features](#features)
- [Laws we cover](#laws-we-cover)
- [How it works](#how-it-works)
- [How verification works](#how-verification-works)
- [Evaluation results](#evaluation-results)
- [Known limits](#known-limits)
- [Privacy and security](#privacy-and-security)
- [Tech stack](#tech-stack)
- [Repo structure](#repo-structure)
- [Run the tests](#run-the-tests)
- [Adding law safely](#adding-law-safely)
- [Deploy](#deploy)
- [API](#api)
- [Team](#team)
- [Disclaimer](#disclaimer)

## What it does
Type what happened. Get your rights, a deadline countdown, the right agency, a draft letter and a WhatsApp summary, in English, Bahasa Malaysia, Chinese or Tamil. No account, nothing stored. Legal information only, not legal advice.

**Three promises the code keeps**
1. **Only verified law.** Every fact comes from official text (Acts, ministries, tribunals) and carries a source link. Anything not yet checked is kept out of answers.
2. **Deadlines are computed, never guessed.** Dates come from plain code, not from the AI.
3. **Honest about gaps.** If a topic is not covered, the app says so and points to Legal Aid (Jabatan Bantuan Guaman).

## Demo
- Open the live site and press **Take the tour**, or add `?demo=1` to use the recorded sample answers without calling the AI.
- Example to try: tap **Work** under "Or start from an example" (*"I was fired and my employer has not paid my last salary."*).

### Run it on your own computer (no AWS, no cost)
A fresh clone has no `frontend/config.js`, so the page uses the recorded sample answers and never calls AWS.
```
python -m http.server 8123 --directory frontend
```
Open http://localhost:8123 and tap one of the 11 examples. Recorded answers exist in English and Malay, and the Share tab shows a "Sample answer (offline demo)" badge. A typed question that is not one of the examples needs the deployed API.

## Features
| Feature | What it does |
| --- | --- |
| Check my situation | guided questions, then rights with sources, a deadline, an action plan, the agency, documents to bring, a draft letter and a WhatsApp summary. One round of clarifying questions and follow-up questions. |
| Ease of use | four interface languages (Chinese and Tamil still need review by a native speaker), the chosen language is remembered between pages (in this browser only), plain-words mode, voice typing and read aloud where the browser supports them. |
| Photo, PDF or Word file | reads the words, dates and amounts, for you to check and edit instead of typing. |
| Where to go | verified office details by state, process stages and calendar reminders. |
| Learn pages | one page per topic, built from the verified facts (`frontend/learn/`). |
| Offline demo | recorded sample answers for the 11 examples in English and Malay, shown with a badge when the service cannot answer (see `docs/LEASE.md`). Their case dates move to today, so the letter and the deadline match the example's date. |
| Trust, privacy and usage pages | the latest test numbers, the privacy page with its proof, and an anonymous usage count page. |
| SOS button | call 999, or a ready WhatsApp or email message with your location, kept up to date while open. You press send. |
| Emergency numbers | after you press the button, a red "Call first" block at the top of the deadline card shows 999, 15999 (Talian Kasih) or 997 (scams) with what to say on the call. |
| Waiting screen | while the answer is made: an "Analysing" button, four stages (reading, law check, deadline, writing), a progress bar, a tip and **Cancel**. Motion is off if your device asks for less. |
| Language switch | change the language after an answer and the answer is asked again in the new language (one extra analysis). |
| Installable | web app with a cached shell for weak signal. |
| Gavel intro and guided tour | A 3-second court-gavel intro once per session, then an optional 30-second, 7-step tour (`frontend/intro.js`, `frontend/tour.js`). Both can be skipped. |
| Laws we cover | Search, filter and sort every topic in the law base, with Acts and last-verified dates (`frontend/laws.html`). |
| How it works | A scroll-driven story and the request path, with live numbers (`frontend/how.js`). |
| Phone and desktop layouts | Phones get the answer in six tabs with a bottom action bar; desktops get a sticky step card beside a live answer panel (`frontend/layout.js`). |

![Map of every feature and how far it got](docs/features-map.svg)

Statuses are kept by hand in `scripts/features_map.py`.

## Laws we cover
<!-- LAWS:START -->
| Category | Topics | Verified facts |
| --- | ---: | ---: |
| Work and employment | 15 | 195 |
| Family and children | 20 | 240 |
| Home, land and property | 18 | 215 |
| Money, consumer and business | 27 | 333 |
| Police, crime and courts | 41 | 441 |
| Government and public services | 16 | 141 |
| Health and safety | 13 | 145 |
| Transport and travel | 7 | 77 |
| Online and data | 7 | 79 |
| Community and culture | 10 | 110 |
| **All** | **174** | **1976** |

1976 verified legal facts, 174 topics, 204 Acts and official sources, last checked 2026-12-06. Generated by `tools/build_law_index.py`.
<!-- LAWS:END -->

Browse every topic on the [Laws we cover page](https://d19uik703m3ers.cloudfront.net/laws.html). This table is generated by `tools/build_law_index.py` and CI fails if it is out of date.

![Map of verified legal facts by topic, with unverified and uncovered topics](docs/law-map.svg)

## How it works
```mermaid
flowchart LR
  U[Browser or phone] --> CF[CloudFront]
  CF --> S3[(Private S3: site)]
  U --> API[API Gateway, throttled]
  API --> L[AWS Lambda, Python 3.12]
  L --> B[Amazon Bedrock: Claude Haiku 5.5, then Nova 2 Lite, then GPT-6 Luna]
  L --- F[Verified facts and deadline code]
```

```mermaid
sequenceDiagram
  participant P as Person
  participant W as Web app
  participant A as API Gateway
  participant L as Lambda
  participant B as Bedrock
  P->>W: Types what happened and agrees to share
  W->>A: POST /analyze
  A->>L: Request (throttled, daily cap)
  L->>L: Picks verified facts for the topic
  L->>B: Facts and question, structured tool call, Guardrails
  B-->>L: Rights with fact IDs
  L->>L: Checks every citation, computes the deadline in code
  L-->>W: Rights, deadline, plan, letter, summary
  W-->>P: Answer in the chosen language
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
3. Answers cite fact IDs, and the app shows each source. Points with no source are marked as such.
4. Deadlines come from `backend/deadlines.py`.

No lawyer has reviewed the facts.

## Evaluation results
Numbers come from `frontend/trust.json`, written by `evals/run.py` (see `docs/EVALS.md`). The latest run is shown on the [Trust page](https://d19uik703m3ers.cloudfront.net/trust.html).

<!-- EVAL:START -->
| Cases | Passed | Answers with a source | Average time | Run | Source |
| ---: | ---: | ---: | ---: | --- | --- |
| 183 | 98% | 99% | 8.6 s | 2026-12-17 | local handler |

Model: global.anthropic.claude-haiku-5-5. Generated from `frontend/trust.json`.
<!-- EVAL:END -->

**How to read this.** The 183 cases run through the app's own handler on a laptop, **without the safety filter** the live app uses. 179 passed. The four failures are listed in [evals/report.md](evals/report.md): two answers contain the word "guaranteed" (in the one we could reproduce the answer says money back is *not* guaranteed, so the check is probably too blunt), one Tamil answer had no source, and one Tamil question was blocked. We did not change any case to make a number look better.

**Harder extra set.** 300 more cases (violence, children, emergencies, trick messages), run on 17 December **with** the safety filter: 227 passed (76%). Not all failures are reviewed yet; they include 10 refusals, some missing 999 or 15999, and many cases classed differently from what the test expected. They are not part of the figures in the table above.

**Also tested.** 112 human scenarios (messy, four languages, follow-ups, files), run offline with a stand-in AI ([report](evals/human/report-offline.md)): 107 of 118 turns passed. The 11 that failed are mostly emergency numbers the web answer does not return yet. A further 300 evaluation cases are written (`evals/cases_extra.yaml`, `evals/cases_extra2.yaml`) but **have not been run on the AI yet**, so they are not counted anywhere.

## Known limits
- **No lawyer has reviewed the facts.** Chinese and Tamil text is machine-translated and not yet read by a native speaker.
- **The safety filter no longer blocks by topic.** Its last denied topic ("evading the law") refused victims who said they did not want the police, so it was removed on 17 December. Requests to hide a crime or drugs now reach the AI, which refused them in our tests but could answer differently on another run. The prompt-attack and personal-data filters stay.
- **Web answers do not carry 999 from the server** (the page shows it in a red "Call first" block after the answer). Legal Aid has no verified office in our data yet, there is no one-tap Quick exit button (SOS replaced it; Esc three times still leaves), and the draft letter is still short.
- **Not tried on live:** the real-phone SOS test.
- **Specs written, not built:** four Kiro specs in `.kiro/specs`; no task is ticked yet.

## Privacy and security
- Nothing you type is stored by the app's servers. Logs hold counts and metadata only. Evidence for each claim: [privacy proof](docs/PRIVACY_PROOF.md).
- Your text goes only to Amazon Bedrock for the AI step, and only after you tick the consent box. The models are `global.` inference profiles, so that step may be processed outside Malaysia.
- No accounts, no cookies for tracking, no third-party scripts or fonts. The content security policy allows only this site and its own API.
- Amazon Bedrock Guardrails and API throttling are on, with a daily cap of 200 calls to the main function. AWS WAF is in the template but off on the live stack, because its fixed daily charge does not fit the sandbox budget. Logs are kept 7 days. An AWS Budget of USD 20 a month alerts at 50, 75 and 90%. See `docs/SECURITY.md`.

## Tech stack
Static HTML, CSS and vanilla JavaScript (no build step) on CloudFront and a private S3 bucket; API Gateway; Python 3.12 on AWS Lambda (standard library and boto3 only); Amazon Bedrock (Claude Haiku 5.5, fallback Nova 2 Lite); AWS SAM/CloudFormation; unittest, ruff, html-validate and gitleaks in CI.

## Repo structure
```
backend/      Lambda code, verified facts (facts/*.md), deadline code, data (agencies, categories)
frontend/     The site: index.html, laws.html, trust/impact/privacy pages, learn/ (generated), data/laws.json (generated)
infra/        template.yaml (everything in one SAM file)
tests/        unit tests, including contrast and layout checks
tools/        build_learn.py, build_law_index.py, smoke.py, screenshots.md
scripts/      draw the three maps
evals/        183 test situations, 300 harder extra ones, 112 human scenarios (evals/human), the runner and its reports
kiro-audit/   an audit of the safeguards (python kiro-audit/run_all.py)
.kiro/        steering files and four specs for the next improvements
docs/         banner, maps, security, evals, demo script, privacy proof, evidence/ (dated proof and test results)
```

## Run the tests

![Map of the automated tests: one box per area, one square per test](docs/tests-map.svg)

Regenerate with `python scripts/tests_map.py`. It runs the tests, so a red square means a real failure.
```
python -m unittest discover -s tests -v
```

**1,208 automated tests** (17 December 2026). They run by themselves on every pull request and on every push to `main`; the CI badge at the top shows the latest result.

| Check run automatically | What it catches |
| --- | --- |
| Unit tests (`tests/`) | wrong deadlines, broken citations, missing translations, danger words, over-long input, a backup model overruling a refusal, SOS links |
| Generated pages | learn pages and the law table that no longer match the facts |
| Eval cases | a malformed test case (the full 183-case run calls Bedrock and is run by hand) |
| Python lint (ruff) and compile | code errors |
| HTML validity | broken pages |
| Secrets scan (gitleaks) | a key or password anywhere in the history |

See `.github/workflows/ci.yml`.

## Adding law safely
1. Read the official text. News and law-firm blogs are only leads.
2. Add the fact to the right file in `backend/facts/` with an ID, the source URL and the date you verified it.
3. Put anything unchecked under `## Not yet verified (do NOT use in answers)`.
4. Add a test, then run `python scripts/law_map.py` to refresh the map.
5. Run `python tools/build_learn.py` and `python tools/build_law_index.py` and commit what they change.

## Deploy
1. Get an active lease on aws-sandbox.eliteacademy.id and sign in with your SSO login. **Never create IAM users or access keys. Never commit credentials.** The sign-in is short-lived and the sandbox lease, with the access it gives, ends about 2 January 2027.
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

**Redeploy the live site as it is set up now** (WAF off, existing settings kept):

    .\deploy.ps1 -Stage prod -NoWaf

**Go back to the last working version:** `git checkout v1.2-lock`, then run the same command.

### Optional custom domain
1. In AWS Certificate Manager in **us-east-1** (CloudFront requires that region), request a certificate for your domain and validate it.
2. In `infra/template.yaml`, uncomment the `DomainName` and `CertificateArn` parameters and the lines marked "custom domain", and change the `SiteUrl` output as its comment says.
3. Add `DomainName=...` and `CertificateArn=...` to the parameter list in the deploy script you use.
4. Point your DNS record for the domain at the CloudFront domain name.

## API
- `POST /analyze` – body: `situation`, `language` (en/ms/zh/ta), `area`, `when`, `exact_date`. Returns rights (each with a cited fact ID), deadline, plan, letter, WhatsApp summary.
- `POST /feedback` – body: `helpful` (true/false), `area`. Logs only those two values. No user text is ever stored.
- `POST /followup` – a follow-up question about the answer on screen. `POST /extract` – reads the words in a photo, PDF or Word file. `POST /event` – counts a button press (action name and area only).
- `GET /health` – `{"ok": true}`.
- Every answer carries `rights`, `deadline`, `action_plan`, `agency`, `documents`, `letter`, `whatsapp`, the `sources` it cites and the date the facts were checked. Errors are plain: 400 (input refused), 422 (the safety filter), 502 (no model reachable), 503 (daily cap).

## Team
Team Spark Surge, Universiti Tun Hussein Onn Malaysia (UTHM).

- Work on a branch, open a pull request, one reviewer approves, then merge to `main` and delete the branch.
- Keep this repo **private** until the programme ends. No keys, passwords or personal data in the repo, video or deck.

## Disclaimer
HAK AKU gives legal information only, not legal advice. It is not a lawyer and not an official government service. The AI can be wrong and laws change, so check the source and get advice, for example from Jabatan Bantuan Guaman, before you act.

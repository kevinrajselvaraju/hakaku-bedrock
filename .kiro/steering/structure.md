---
inclusion: always
---

# HAK AKU: folder layout

Sources: the "Layout" section of `CLAUDE.md` and the "Repo structure" section of `README.md`, copied as written, then a list
of other folders found in the repository on 16 December 2026. The second list describes what exists. It adds no rules.

## Layout (CLAUDE.md)
- `backend/app.py` - handler, system prompt (it gets only the TODAY line, the Malay names and the verified facts with IDs), `give_answer` tool schema, answer validation
- `backend/deadlines.py` - deadline arithmetic and deadline card text (en, ms)
- `backend/facts/*.md` - verified legal facts with IDs and sources; `factsload.py` loads them
- `frontend/` - `index.html`, `sw.js`, `manifest.webmanifest`, `assets/`
- `tests/` - unittest

## Repo structure (README)
```
backend/      Lambda code, verified facts (facts/*.md), deadline code, data (agencies, categories)
frontend/     The site: index.html, laws.html, trust/impact/privacy pages, learn/ (generated), data/laws.json (generated)
infra/        template.yaml (everything in one SAM file)
tests/        unit tests, including contrast and layout checks
tools/        build_learn.py, build_law_index.py, smoke.py, screenshots.md
scripts/      draw the three maps
evals/        test situations and the evaluation runner
docs/         banner, maps, security, evals, demo script, GitHub setup
```

## Backend files (README, "How it works")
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

## Also present in the repository (checked 16 December 2026)
| Path | What is there |
| --- | --- |
| `backend/*.py` | `app.py`, `deadlines.py`, `factpick.py`, `factsload.py`, `intake.py`, `letters.py`, `mask.py`, `quota.py`, `scrub.py`, `stats.py`, `stream_app.py`, `summary.py`, `telegram.py` |
| `backend/data/` | `agencies.json`, `categories.json`, `checklists.json`, `processes.json` (the page keeps copies of `agencies.json` and `processes.json` in `frontend/data/`) |
| `backend/rules/` | topic rule files loaded into the prompt |
| `backend/templates/` | letter templates in English and Malay |
| `frontend/demo/` | recorded sample answers (11 examples, English and Malay) |
| `frontend/learn/` | generated learn pages (never edit by hand) |
| `frontend/*.js`, `*.css`, `*.html` | `nav.js`, `layout.js`, `tour.js`, `intro.js`, `how.js`, `motion.js`, `bg.js`, `theme.js`, `glass.css`, `v4.css`, and the pages `laws.html`, `how.html`, `trust.html`, `impact.html`, `privacy.html` |
| `tools/` | `build_learn.py`, `build_law_index.py`, `smoke.py`, `screenshots.py`, `make_images.py` |
| `scripts/` | `features_map.py`, `law_map.py`, `tests_map.py`, `treemap.py` |
| `evals/` | `cases.yaml`, `run.py`, `pick_recall.py`, `report.md`, `README.md` |
| `docs/` | security, lease, checklist, model choice, evidence screenshots (`docs/evidence/`), review reports (`docs/KIRO_feedback.md`, `docs/KIRO_checklist_review.md`) |
| `kiro-audit/` | offline audit scripts and a red-team runner (`run_all.py`) |
| `.kiro/specs/` | Kiro specs (`emergency-and-ai-safety`) |
| `.github/workflows/ci.yml` | CI: unit tests, generated-page checks, eval schema check, ruff, html-validate, gitleaks |
| top level | `README.md`, `CLAUDE.md`, `CHANGELOG.md`, `deploy.ps1`, `deploy.sh`, `ruff.toml`, `.htmlvalidate.json` |

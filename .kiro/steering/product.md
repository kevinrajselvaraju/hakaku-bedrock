---
inclusion: always
---

# HAK AKU: product

Sources: `CLAUDE.md` and `README.md`. Rules are copied as written. Nothing here is new.

## What it is
Know-your-rights app for Malaysia (AWS CendekiAwan 2026). Legal information only, not legal advice.

From the README: "Type what happened. Get your rights, a deadline countdown, the right agency, a draft letter and a WhatsApp summary, in English, Bahasa Malaysia, Chinese or Tamil. No account, nothing stored."

## Who it is for
People in Malaysia who want to know their rights ("HAK AKU – Know Your Rights in Malaysia"). The app works in English, Bahasa Malaysia, Chinese and Tamil, needs no account, and can also be used through an optional Telegram bot.

## Competition and goal
Team Spark Surge, Universiti Tun Hussein Onn Malaysia (UTHM). AWS CendekiAwan 2026, category GovTech & Social Impact.

The README and CLAUDE.md do not contain a written goal sentence beyond the three promises below. The team should add one here.

### Three promises the code keeps (README)
1. **Only verified law.** Every fact comes from official text (Acts, ministries, tribunals) and carries a source link. Anything not yet checked is kept out of answers.
2. **Deadlines are computed, never guessed.** Dates come from plain code, not from the AI.
3. **Honest about gaps.** If a topic is not covered, the app says so and points to Legal Aid (Jabatan Bantuan Guaman).

## What it will never do
Rules from `CLAUDE.md`, copied as written:

### Legal content
- Add or change legal facts only in `backend/facts/*.md`, each with an official source URL and a verified date. Never from memory.
- Do not claim partnerships, user numbers or lawyer review that do not exist.

### Privacy and security
- Never log or store user text, or send it anywhere except the Bedrock call. Logs hold metadata only.
- No credentials, keys, account IDs or personal data in the repo. The repo stays private until the programme ends.

### Architecture
- Models: Claude Haiku 5.5, fallback Nova 2 Lite. Both IDs are `global.` inference profiles, so do not claim processing stays in Malaysia.
- Never create IAM users or access keys.

### Disclaimer (README)
HAK AKU gives legal information only, not legal advice. It is not a lawyer and not an official government service. The AI can be wrong and laws change, so check the source and get advice, for example from Jabatan Bantuan Guaman, before you act.

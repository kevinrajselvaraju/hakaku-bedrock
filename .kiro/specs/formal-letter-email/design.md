# Design: Formal letter and email

## Where the code is today (read 17 December 2026)

- `backend/letters.py`: `pick()` chooses one of 7 templates by area and words; `instruction()` pastes the whole template into the system prompt; `finish()` turns `(gap)` text into placeholders and fills only `[REPLY BY]`.
- `backend/app.py`: `give_answer.letter` is "max 220 words"; `clean()` cuts it at 2,500 characters; `finish()` calls `letters.finish()`. `ACTIONS` is `{"letter_pdf", "calendar_add", "whatsapp_share", "copy_letter"}`.
- `[DATE]` is not filled by the app today (it stays a placeholder).
- `tests/test_templates.py` forbids digits, "s." and round brackets in templates. The new templates have numbered paragraphs and `(a)` lists, so this test changes in task 1 (it keeps the "no law, no amounts" rule).
- Page: the letter is `#letter` in `frontend/index.html`, printed with `body.print-letter`.

## Decision 1: who writes the letter text (needs the team's choice)

| | A. Code builds the letter (recommended) | B. Model writes the whole letter (the brief's R5) |
|---|---|---|
| How | Code fills the template. The model returns only a small `letter_fields` object (job title, period, amounts and dates the person typed) and at most one 60-word "what happened" paragraph. | The model returns a 350 to 450 word letter that follows the template. |
| Extra output tokens | about 60 to 100 | about 300 to 450 (more in zh and ta) |
| Time | about the same as today | adds seconds; may break the 12 s average (today 8.6 s) |
| Safety | forbidden phrases and invented facts cannot appear in code-built text | needs the phrase filter and invented-detail checks on every answer |
| Tailoring | the facts paragraph is the only free text | whole letter adapts |

Recommendation: A. The same measurement step (task 4) decides B if the team prefers it. The rest of the design works for both.

## Pieces

1. **Templates** (`backend/templates/*.md`, en and ms): the brief's structure; optional lines start with `?? `; numbered paragraphs use `{n}.` markers so code numbers them.
2. **`letters.build(template, fields, answer, today, lang)`**: fills `[DATE]`, `[REPLY BY]`, `[AGENCY NAME]`, `[DOCUMENTS LIST]` and the typed fields; builds the law paragraph from the cited fact IDs (Act name and section from `factsload`); drops empty optional lines; numbers paragraphs (Malay from 2).
3. **`letters.sanitize(text)`**: removes forbidden phrases and any Act name or section the model wrote outside the law paragraph.
4. **`letters.to_email(letter, lang)`**: pure function, used by tests. The page has the same logic in JS, checked by a test that runs both on the same sample.
5. **Page**: Letter / Email switch, "Send by email" form (all on the device), required-placeholder list, mailto / clipboard / `.eml` paths. Strings in four languages.
6. **Print CSS**: A4 layout for the new letter.

## Privacy

No log field, no stored text. `/event` carries only the action names `letter_email` and `letter_eml`. Tests prove no network call carries the address or letter.

## Measurement

About 20 letter-producing cases with `python evals/run.py --only`, before and after, local handler, under US$1.00 (about 20 to 40 calls). `frontend/trust.json` and `evals/report.md` restored afterwards. Logged in `docs/evidence/eval-spend.md`.

## Risks

- A Malay letter that reads wrongly to a Malay reader: every template is reviewed before merge.
- The fact text in the law paragraph is English (legal facts stay English).
- Long letters in zh and ta can pass the mailto limit: the clipboard path covers it.

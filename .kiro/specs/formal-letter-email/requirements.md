# Requirements: Formal letter and email

AWS CendekiAwan 2026, Day 2 improvement. **Status: draft for team approval (17 December 2026). No code is written until it is approved.**
It replaces "Feature 4" of the final feature sprint.

## Goal

The draft letter is a 60 to 85 word note (measured: the seven English templates are 59 to 84 words). It becomes a complete formal
Malaysian letter, in order: sender, date, recipient, reference, salutation, subject, numbered paragraphs, request with a date,
enclosures, close, signature. An email version is made from the same letter. The worked examples for unpaid wages (English,
formal Malay, email) in the team's brief are the bar: same parts, same order, same tone.

## Glossary

- **Template**: a file in `backend/templates/` (7 templates, `en` and `ms`). Structure and placeholders only, no law.
- **Required placeholder**: a `[PLACEHOLDER]` the letter cannot be sent without. **Optional line**: a line marked `?? ` in a template.
- **Law paragraph**: the numbered paragraph that names the Act and section, filled by code from cited fact IDs.
- **Email version**: the letter turned into email text by code, with no model call.

## Requirements (EARS)

### R1. Formal structure
1. EVERY template (7, `en` and `ms`) SHALL contain, in this order: sender block; `[DATE]`; recipient block; `Our ref` line (optional);
   salutation; `RE:` / `PER:` subject in capitals naming the period, item or property and the person; the opening line;
   numbered paragraphs (background, facts in date order with a lettered breakdown where money is involved, what the person
   already did (optional), law paragraph, lettered request ending "on or before `[REPLY BY]`", enclosures, next step); the close;
   "Yours faithfully," / "Yang benar,"; signature dots; `[NAME]` and IC line; `Enclosures` / `Lampiran`; `cc` / `s.k.` (optional).
2. IN Malay the opening line is unnumbered and numbering starts at 2; in English numbering starts at 1 after the opening line.
3. THE next-step paragraph SHALL be polite and neutral: the person prefers to resolve it directly, and otherwise intends to seek
   the help of `[AGENCY NAME]`.
4. The `unpaid_wages` templates SHALL match the team's worked examples closely; the other six use the same structure, with the
   case-specific content listed in the brief (dismissal, deposit, consumer, PDPA access, Legal Aid, general complaint).

### R2. The law paragraph is filled by code
1. WHEN an answer cites verified fact IDs THE SYSTEM SHALL build the law paragraph in code from those IDs only (after unknown IDs are dropped): Act name and section from `backend/facts` via `factsload`, then the fact's text exactly as the answer shows it.
2. IF a cited fact has no section THEN the Act name alone. IF nothing is cited THEN one fixed sentence asking the other party to confirm their position in writing (en, ms).
3. THE model SHALL NOT write Act names or section numbers in the letter. IF it does THEN code removes them outside the law paragraph (tested).

### R3. The app fills what it knows
1. `[DATE]` today's date (`deadlines.fmt`); `[REPLY BY]` today plus `REPLY_DAYS`; `[AGENCY NAME]` the official name from `agencies.json` in the letter's language; `[DOCUMENTS LIST]` the answer's documents as a comma list.
2. `[AMOUNT RM]` and dates ONLY when the person typed or confirmed them. Every other placeholder stays exactly as written.

### R4. Optional lines
1. WHEN the person prints, downloads, copies or emails THE SYSTEM SHALL remove each optional line whose placeholders are still empty and redo the numbering without gaps. Required placeholders still empty are listed first (R6.3).

### R5. The model's part stays small and safe
1. THE letter SHALL NOT contain threats, outcome promises or the phrases "without prejudice", "letter of demand", "legal action will be taken", "final notice", "we will sue" (en and ms equivalents); code removes them (tested).
2. THE letter SHALL NOT contain an invented name, date, amount, reference number or address.
3. THE answer length cap (checklist C2) SHALL stay; the cut in `clean()` rises only to the longest filled template in four languages plus 20%.
4. Time limits (T1) SHALL hold: average under 12 s and slowest under 20 s on the measured cases, and the pass rate SHALL NOT drop. Otherwise the change is not kept (see design, decision 1).

### R6. Email version and "Send by email"
1. THE email version SHALL be made by code from the letter, with no model call: subject from the `RE:`/`PER:` line in sentence case; sender block, date, recipient block, signature dots and `Our ref` dropped; body keeps the salutation, opening line, numbered paragraphs and close; sign-off "Yours faithfully," then `[NAME]`, IC and `Tel`; `Enclosures` becomes `Attachments`.
2. THE page SHALL offer a Letter / Email switch; Copy copies the version shown.
3. WHEN the person chooses to send, THE page SHALL list each required placeholder still empty and ask them to fill it in or confirm.
4. "Open in my email app" SHALL open a `mailto:` link. IF the link would pass 1,800 characters THEN the full email is copied to the clipboard, `mailto:` opens with the subject and a line saying to paste, and the page says so. Text is never cut.
5. "Download as email file (.eml)" SHALL produce To, Cc, Subject, Date, MIME-Version, `Content-Type: text/plain; charset=UTF-8`, `Content-Transfer-Encoding: 8bit` and the full body.
6. THE page SHALL say under the buttons: your email app sends it, not HAK AKU; attach your documents yourself; keep a copy and note the date.
7. NO server-side email of any kind. NO agency email address unless it is in `agencies.json` with an official source and date.
8. Only the actions `letter_email` and `letter_eml` are counted through `/event`. The address, subject and text are never sent anywhere. Quick exit clears the form.

### R7. Languages
1. `en` and `ms` templates are written in full and marked for review by a Malay reader before merge.
2. For `zh` and `ta` the team chooses one of: (A) the letter in Bahasa Malaysia with a short note above it in the user's language and a switch to English; (B) the letter in the user's own language; (C) a choice on the page. Only the choice is built. **Not decided.**
3. EVERY new page string exists in `en`, `ms`, `zh`, `ta` (zh and ta marked machine-translated).

### R8. Accessibility and layout
1. New controls are real labelled buttons, keyboard reachable, at least 44 by 44 px, pass `tests/test_contrast.py`, work on a 375 px phone, on desktop and in `?demo=1`.
2. Print and PDF: A4, 11 to 12 pt body, line spacing 1.15 to 1.5, hanging paragraph numbers, signature block kept together.

## Non-functional

No new package, no AWS resource, no log field, no stored user text (CLAUDE.md). No legal fact, number, address or email from memory.
`python kiro-audit/run_all.py` SHALL NOT get worse after any task.

## Out of scope

Sending email from the server; attaching files; letters in other templates than the seven; saving letters; agency email addresses.

## Open questions

1. Design decision 1 (who writes the letter text: code or model).
2. zh and ta letters: A, B or C (R7.2). The brief recommends A.
3. The law paragraph shows the fact text in English (legal facts stay English, CLAUDE.md), so a Malay letter has an English sentence in it. Accept, or leave the fact text out and name only Act and section?
4. Who reads each Malay template, and by when?

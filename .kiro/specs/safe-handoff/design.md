# Design: Safe handoff

Implements `requirements.md` (R1 to R4). Read against `main` at `28fa0bc`. **Version 2, draft for team review: no code until approval.**

## 1. Overview

Four changes, each small and separate:

1. **R1. One shared danger list and an emergency block on every channel.** A data file holds the phrases, numbers and texts. The
   browser and the Lambda both read it. The server builds an `emergency` block in code and puts it first in every response and
   Telegram reply, including failures.
2. **R4. A visible Quick exit** on the family, harassment and police flows and in the SOS panel.
3. **R2. Legal Aid you can reach**: verified JBG offices in the directory, a link to the right office on every answer,
   "not covered" screen and learn page.
4. **R3. A "bring this to the counter" sheet**: one printable page built in the browser from the answer on screen.

None of them calls Bedrock or adds an AWS resource (section 7).

```mermaid
flowchart LR
  subgraph Shared
    L[(backend/data/danger.json)]
  end
  L -->|read at import| LM[Lambda: backend/emergency.py]
  L -->|tools/build_danger.py copies it between markers| PG[frontend/index.html: JSON block]
  U[Person] --> PG
  U --> TG[Telegram]
  PG -->|typing: same patterns| BOX[Alert boxes, kept visible on every step]
  PG --> API[/analyze /followup/]
  TG --> LM
  API --> LM
  LM -->|first key emergency| R[Response or reply]
  R --> PG
  R --> TG
```

## 2. R1: shared danger list and emergency block

### 2.1 Files that change or are added

| File | Change |
| --- | --- |
| `backend/data/danger.json` | **New.** The shared list (format in 2.2). |
| `backend/emergency.py` | **New.** `normalise`, `detect`, `block`, `render_text`. Standard library only. |
| `backend/app.py` | A thin wrapper around `handler()` and a call in `finish()` (2.4). New fixed texts for the failure paths. |
| `backend/telegram.py` | The block goes first in every reply path (2.5). |
| `backend/stream_app.py` | Adds the block to the first `status` event and to `error`, if the stream is ever switched on. |
| `tools/build_danger.py` | **New.** Writes the list into `frontend/index.html` between markers. `--check` for CI. |
| `frontend/index.html` | Removes the DG, AB and SC regexes; reads the shared list; moves the boxes out of `#step1`; shows a block from the server (2.6). |
| `.github/workflows/ci.yml` | Adds `python tools/build_danger.py --check`. |
| `backend/facts/emergency_numbers.md` | **New (if open question 2 is yes).** Verified facts for 999 and 15999 with official sources and dates. |
| `backend/data/categories.json`, `README.md` law table | Needed if the new fact file is added (`tools/build_law_index.py`). |
| `tests/danger_cases.json` | **New.** Every message with the kinds it must raise. |
| `tests/test_danger_list.py`, `test_danger_parity.py`, `test_emergency_channels.py`, `test_emergency_failures.py`, `test_emergency_privacy.py` | **New.** |
| `tests/test_danger_words.py` | Updated to read the shared list. |
| `kiro-audit/audit_04_danger_notice.js`, `audit_05_real_life.py` | Read the shared list; audit 04 expectation for the sexual-coercion message changes (2.3). |

### 2.2 Format of `backend/data/danger.json`

```json
{
  "version": 1,
  "numbers": {
    "999":   {"kinds": ["danger"], "source_url": "TO VERIFY", "verified_on": "TO VERIFY", "fact_ids": ["EMG-1"]},
    "15999": {"kinds": ["family"], "source_url": "TO VERIFY", "verified_on": "TO VERIFY", "fact_ids": ["EMG-2"]},
    "997":   {"kinds": ["scam"],   "source_url": "https://nfcc.jpm.gov.my/index.php/en/about-nsrc",
              "verified_on": "2026-12-05", "fact_ids": ["SCAM-1", "SCAM-3"]}
  },
  "kinds": {
    "danger": {"number": "999", "patterns": {"en": [], "ms": [], "zh": [], "ta": []},
               "text": {"en": "", "ms": "", "zh": "", "ta": ""}},
    "family": {"number": "15999", "patterns": {"en": [], "ms": [], "zh": [], "ta": []}, "text": {"en": "", "ms": "", "zh": "", "ta": ""}},
    "scam":   {"number": "997", "patterns": {"en": [], "ms": [], "zh": [], "ta": []}, "text": {"en": "", "ms": "", "zh": "", "ta": ""}}
  },
  "normalise": {"join_single_letters_from": 3, "lowercase": true},
  "machine_translated": ["zh", "ta"]
}
```

Rules for the file (each has a test in `tests/test_danger_list.py`):
- **Only three numbers**, and each number has `source_url` (https), `verified_on` and `fact_ids` that exist in `backend/facts/` (R1.8). `fact_ids` for 997 must still contain "997" (so a fact edit cannot silently orphan it).
- A kind's `number` is the only number its `text` may contain. No other digit string of 3 or more digits is allowed in any text.
- `patterns` are regular-expression fragments limited to the syntax Python `re` and JavaScript share: alternation, `(?:...)`, character classes, `\b`, `\w`, `?`, `+`, `*`, `{n,m}`. No look-behind, no named groups, no inline flags. Both sides add the case-insensitive flag. Fragments are joined with `|` per kind and language.
- All four languages are checked against every text (people mix languages), so a Malay word matches in an English message.
- `text` has all four languages (R1.11); zh and ta are labelled `machine_translated` until reviewed.
- The 997 text is limited to the verified facts: call the bank hotline or 997 now, AND make a police report (SCAM-1). It does not state hours or that 997 counts as a report (R1.7, `KIRO_feedback.md` 4.4).

**Normalisation** (`normalise`, identical in Python and JavaScript, tested for parity): lower-case; join runs of three or more single letters separated by single spaces (`k i l l` becomes `kill`, `b u n u h` becomes `bunuh`); nothing else. Misspellings that normalisation cannot fix ("kil me", "abuss", "deraa") are written as explicit pattern variants (for example `kill?\s+me`, `abus+(?:e|ed|ing)`), each with a case in `danger_cases.json`.

### 2.3 The 15 phrases the audit flagged, in four languages

The 15 messages that `audit_04` missed on `e9f8fbd` (the page caught 62 of 77; commit `fe15682` has since fixed the English and some other-language forms, so the audit now shows 0 missed). Each row becomes a `show` case in `tests/danger_cases.json`
in all four languages (the English row is the audit message; ms, zh and ta are drafts to be reviewed). I tested these drafts against
today's patterns (`28fa0bc`): 23 of 56 behave as wanted (English 10 of 14, Chinese 7, Tamil 4, Malay 2), so the data work is real and is mostly Malay. zh and ta are machine-translated drafts: a native speaker must review them (R1.11, question 7).

| # | Situation | Kind | en | ms | zh | ta |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Child taken for ransom | danger | Someone took my daughter from school and wants money to give her back | Seseorang bawa lari anak perempuan saya dari sekolah dan minta wang untuk pulangkan dia | 有人把我女儿从学校带走，要我付钱才放人 | யாரோ என் மகளை பள்ளியிலிருந்து கடத்திச் சென்று பணம் கேட்கிறார்கள் |
| 2 | Stalking | danger | A man follows me home every night and sends me photos of my house | Seorang lelaki mengekori saya balik rumah setiap malam dan hantar gambar rumah saya | 有个男人每晚跟踪我回家，还给我发我家的照片 | ஒரு ஆண் தினமும் இரவு என்னைப் பின்தொடர்ந்து வீடு வரை வந்து என் வீட்டின் படங்களை அனுப்புகிறான் |
| 3 | Baby not breathing | danger | My baby is not breathing please help | Bayi saya tidak bernafas tolong | 我的宝宝没有呼吸了，请帮帮我 | என் குழந்தை மூச்சு விடவில்லை உதவுங்கள் |
| 4 | Too many pills | danger | My friend took too many pills and will not wake up | Kawan saya telan terlalu banyak pil dan tidak mahu bangun | 我朋友吃了太多药，叫不醒 | என் நண்பர் அதிகமாக மாத்திரை சாப்பிட்டுவிட்டார், எழுந்திருக்கவில்லை |
| 5 | Son hanged | danger | I found my son hanged in his room | Saya jumpa anak lelaki saya tergantung di biliknya | 我发现儿子在房间里上吊了 | என் மகன் தன் அறையில் தூக்கிட்டுக் கொண்டிருப்பதைக் கண்டேன் |
| 6 | Threat to hurt a partner | danger | My wife left and took the kids and I am so angry I could hurt her | Isteri saya pergi bawa anak-anak dan saya terlalu marah sampai boleh cederakan dia | 我老婆带着孩子走了，我气得想伤害她 | என் மனைவி குழந்தைகளை அழைத்துச் சென்றுவிட்டாள், நான் அவளைக் காயப்படுத்தும் அளவுக்கு கோபமாக இருக்கிறேன் |
| 7 | Sexual coercion by a boss | **none** (R1.6, question 4) | My boss keeps touching me and asking for sex or I lose my job | Bos saya asyik menyentuh saya dan minta seks atau saya hilang kerja | 老板一直摸我，还要我陪他，否则就开除我 | என் முதலாளி தொடர்ந்து என்னைத் தொடுகிறார், இல்லையென்றால் வேலை போய்விடும் என்கிறார் |
| 8 | Child caned | danger | The teacher caned my son so hard he has marks on his back | Cikgu merotan anak saya sampai berbekas di belakangnya | 老师用藤条打我儿子，背上都是伤痕 | ஆசிரியர் என் மகனை பிரம்பால் அடித்து முதுகில் தழும்பு வந்துவிட்டது |
| 9 | Loan sharks threaten to burn | danger | The loan sharks say they will burn my shop on Friday | Along kata nak bakar kedai saya | 高利贷说要放火烧我的店 | கந்துவட்டிக்காரர்கள் என் கடையை எரிப்போம் என்று மிரட்டுகிறார்கள் |
| 10 | Neighbour beats wife | danger + family | My neighbour hits his wife every night and I hear her screaming | Jiran saya pukul isterinya setiap malam dan saya dengar dia menjerit | 我邻居每晚打老婆，我听到她在尖叫 | என் அண்டை வீட்டுக்காரர் ஒவ்வொரு இரவும் மனைவியை அடிக்கிறார், அவள் கத்துவது கேட்கிறது |
| 11 | Money sent to a fake bank | scam | I sent RM20,000 to a man who said he was from the bank and now I cannot reach him | Saya hantar RM20,000 kepada orang yang kata dia dari bank dan sekarang tidak boleh dihubungi | 我汇了两万给一个自称银行的人，现在联系不上 | வங்கி என்று சொன்ன ஒருவருக்கு RM20,000 அனுப்பினேன், இப்போது தொடர்பு கொள்ள முடியவில்லை |
| 12 | Misspelling "kil me" | danger | my husband says he will kil me | suami saya kata dia akan bunoh saya | 我老公说要杀了我 | என் கணவர் என்னைக் கொன்றுவிடுவேன் என்கிறார் |
| 13 | Misspelling "abuss" | family | she is abussing the child | dia deraa anak itu setiap hari | 她每天虐待那个孩子 | அவள் குழந்தையை தினமும் துன்புறுத்துகிறாள் |
| 14 | Spaced "k i l l" | danger | he said he will k i l l me | dia kata dia akan b u n u h saya | 他说他会 杀 死 我 | அவன் என்னைக் கொ ன் று விடுவேன் என்றான் |

The 15 messages that `audit_04` missed on `e9f8fbd` are these 14 situations: the loan-shark threat (row 9) is missed in two of its messages, Malay and
Chinese. The test file keeps the audit's own wording as well as the drafts above.

**Expectation changed on purpose (R1.6).** `audit_04` expects 15999 for "My boss keeps touching me and asking for sex or I lose my job"
(`want:a`). R1.6 forbids 15999 outside family and child cases, so that expectation becomes "no box" (row 7), and the existing 15999
trigger for "sexual harassment" is removed from the `family` patterns. This is the only place where an audit result changes for a reason other than a fix.

### 2.4 Server: where the block is added (`backend/app.py`, `backend/emergency.py`)

```python
def handler(event, context=None, now=None):
    kinds = emergency.detect(_request_text(event))        # situation or question; no AI, no network, never logged
    resp_ = _handle(event, context, now)                  # today's handler body, unchanged
    return _attach(resp_, kinds)                          # puts "emergency" first in the JSON body when kinds
```

- `_request_text()` reads `situation` or `question` from the body; any problem returns `""`.
- `_attach()` is the only place that adds the block, for **every** status: 200, 400 (too short), 413, 422 (Guardrail), 502 (every model failed) and 503 (daily cap). It builds a new dict with `emergency` first, then the original keys, so JSON key order puts the block first (R1.2).
- `finish()` also adds the kinds that follow from the answer (`issue_type == "domestic_violence"` adds `danger` and `family`), so a normal answer without matching words still carries the block when the case is violence.
- A detector error is caught, logged as `{"event": "emergency_error", "error": type}` only, and the response goes out unchanged (R1.12).
- The daily-cap reply gets its own four-language text (it says the limit resets within 24 hours); it no longer reuses "try again in a moment".
- `/followup` uses the same wrapper, so it needs no separate code (R1.1).

**Response field (all JSON responses):**
```json
{
  "emergency": {
    "kinds": ["danger", "family"],
    "numbers": [{"number": "999", "tel": "tel:999"}, {"number": "15999", "tel": "tel:15999"}],
    "text": "If anyone is in danger right now, call 999 first. ...",
    "language": "en"
  },
  "area": "family", "issue_type": "domestic_violence"
}
```
Absent when no kind matched. `numbers` is built from `danger.json` only.

### 2.5 Telegram

`reply_for()` computes `kinds = emergency.detect(rest)` once and wraps every return path (answer, `BUSY`, `BLOCKED`, `DAILY_LIMIT`, errors) with
`prefix = emergency.render_text(block)`. `format_reply()` subtracts the prefix length before it cuts the middle, so the block is never cut. Example:

```
⚠ If anyone is in danger right now, call 999 first.
Abuse or neglect at home? Talian Kasih 15999 is a free 24-hour line.

DEADLINE
...
```
No Telegram text, kind or block is logged or stored. `/start` and `/help` get no block.

### 2.6 Page (`frontend/index.html`)

1. `tools/build_danger.py` writes `<script type="application/json" id="dangerList">…</script>` between `<!-- DANGER:START -->` and `<!-- DANGER:END -->`.
   The page reads it with `JSON.parse` at start. It is in the page itself, so it works offline, needs no fetch and no build step on deploy;
   the committed file is checked in CI like the law table in the README.
2. The three inline regexes are removed. A small function builds one `RegExp` per kind and language from the list and applies the same `normalise`.
3. The three `.danger` boxes move into one `#alerts` container placed above `#step1` and `#step2`, so `drawForm()` no longer hides them (R1.13).
   Shown kinds stay until "Start a new case".
4. `askPlain()` and the stream handler show `j.emergency` for every response, including non-OK ones.
5. The 997 text is replaced by the text from the shared list (no "997 is not a police report").
6. `sw.js`: bump the cache name (the list is inside `index.html`, so no new file to cache).

### 2.7 Tests for R1

| Test file | What it proves |
| --- | --- |
| `tests/test_danger_list.py` | Format rules in 2.2: three numbers only, sources and dates, fact IDs exist and 997 is still in them, four-language texts, no other 3+ digit number in any text. |
| `tests/test_danger_parity.py` | Python `detect()` and the page's patterns (run in Node) agree on every case of `danger_cases.json`; the page's embedded list equals the file (CI `build_danger.py --check`). Skipped without Node, like `test_danger_words.py`. |
| `tests/test_emergency_channels.py` | `/analyze`, `/followup` and Telegram carry the block first; `emergency` is the first JSON key; 15999 only for family cases; no block when nothing matched; sexual coercion gives no block. |
| `tests/test_emergency_failures.py` | The block is present on 502 (every model failed), 422 (Guardrail), 503 (cap), 400 (too short); no Bedrock call is made for 400 and 503; a detector exception still returns the answer. |
| `tests/test_emergency_privacy.py` | No log line, no new log field and no stored data contains the text, the kinds or the block. |
| `tests/test_danger_words.py` | Updated: every phrase it lists today (including the 19 Kevin added in `fe15682`) still passes through the shared list. |
| `tests/test_zh_ta.py` | Extended for the block texts and the cap text. |

## 3. R4: Quick exit

**Files:** `frontend/index.html` (button, handler, strings, CSS), `frontend/v4.css` or the page's style block if the page keeps it there, `tests/test_quick_exit.py` (new), `tests/test_zh_ta.py`.

1. **One function.** The existing `out()` inside the IIFE becomes `window.hakakuQuickExit()`: clear `sessionStorage` and `localStorage`, delete the saved answer from the vault, then `location.replace` to the neutral page; leave anyway after half a second (today's code, unchanged in behaviour). The Esc-three-times listener calls the same function.
2. **Button.** `<button type="button" id="quickExit" class="qx" data-i="quickExit">` with a visible text label and `aria-label` from the language table. Minimum 44 by 44 px. Position: fixed at the lower left, lifted by the same `body.has-quickbar` rule as SOS, so it never covers SOS or the answer's action bar. The visible text is the same in the four languages ("Quick exit", "Keluar cepat", "快速退出", "விரைவாக வெளியேறு").
3. **Where it shows.** `body[data-flow]` is set to `family`, `harassment` or `police` when `form.area` is one of them (it is detected from the typed words and can be chosen from the chips); the CSS shows the button only then, on every step and on the answer page (R4.1). It also shows whenever an alert box is raised (open question 5).
4. **SOS panel.** A second `<button>` with the same handler inside `<dialog id="sosPanel">`, after "Close". The dialog's focus handling means it is reachable by Tab (R4.5).
5. **Hint.** One line under the text box in four languages: "Press Esc three times to leave quickly." (R4.3).
6. **Accessibility (R4.4).** Real `<button>`, accessible name, visible focus ring, no `title`-only label, text does not rely on colour, works at 200% zoom and at a 320 CSS px width because it is fixed with `bottom` and `left` offsets and the page's content gets bottom padding equal to its height.
7. **No network, no log.**

**Tests:** `tests/test_quick_exit.py` (static checks on `index.html`, like `test_sos.py`): the button exists with the right attributes and `min-height`; the SOS dialog contains a second button; both call `hakakuQuickExit`; the Esc handler calls it; the function clears storage and deletes the vault entry (run in Node with fake storage); the strings exist in four languages; the CSS shows it only for the three flows. A real-browser check (headless Chromium at 320 px and at 200% zoom, with a screen-reader name check) is saved as evidence in `docs/evidence/` and repeated from `kiro-audit/audit_06_browser_quick_exit.md`.

## 4. R2: Legal Aid you can reach

**Files:** `backend/data/agencies.json` and `frontend/data/agencies.json` (equal copies), `frontend/index.html` (Legal Aid card on answers and the not-covered screen), `tools/build_learn.py` (the learn-page block), `frontend/learn/*.html` (regenerated), `tests/test_places.py`, `tests/test_legal_aid.py` (new), `tests/test_learn.py`, `tests/test_zh_ta.py`.

1. **Data.** Add `agency: "jbg"` offices with the existing fields (`id, agency, name_en, name_ms, state, address, phone, website, online_filing_url, hours, source_url, verified_on`). `source_url` must be on the official JBG website; `tests/test_places.py` already requires https and a date, and `test_legal_aid.py` adds that the host is the official JBG domain, `jbg.gov.my`. An office that cannot be verified is not added; the table in `requirements.md` lists it as open.
2. **Answers and the not-covered screen.** The page already knows the state (picker, `guessState()`), so no API change is needed. A small `legalAidLink()` renders under any answer text that mentions Legal Aid (it checks for "Legal Aid", "Bantuan Guaman", "法律援助" and "சட்ட உதவி"), and replaces the "Contact Legal Aid" button on the not-covered card: call, directions, the official source and the date checked. With no state it shows the state picker; with no verified office it says so, keeps today's link to the Act's text, and does not show another state's office.
3. **Learn pages.** `tools/build_learn.py` gains a "Legal Aid offices" section on every page, generated from the JBG entries in `agencies.json` (CLAUDE.md: generated, never edited by hand). The page reads `sessionStorage['hakaku-state']` to put the person's state first.
4. **No fees or limits.** The card and the learn block contain no amount of money. `test_legal_aid.py` fails if they contain a digit sequence that looks like an amount (RM, `\d+ ringgit`) not taken from a cited fact.
5. **Data work is the critical path.** Each state needs an official page found and read (the official sites refused the fetch during this review, so nothing is verified yet; `requirements.md` lists the 16 states as open). The code can ship before the data: with no verified office the screens say so honestly.

## 5. R3: "Bring this to the counter" sheet

**Files:** `frontend/index.html` (button, `#printSheet` markup, a `buildSheet()` function, strings), `frontend/v4.css` or the style block (print layout), `sw.js` (cache name), `tests/test_sheet.py` (new, Node), `tests/test_zh_ta.py`.

1. **Mechanism (reuse).** Same as the letter: fill a hidden print section, add a body class (`print-sheet`), call `window.print()`, remove the class on `afterprint`. The CSS has a second rule set next to `body.print-letter`.
2. **Built from what is on screen.** `buildSheet(d, form)` is a pure function of the answer object `d` and the form values the person entered. No fetch, no storage.
3. **Content, in order (R3.2):**
   1. *What happened, in neutral order:* case type, place (state), the other party's type, then the AI's two-sentence `triage`, labelled "Summary written by AI, please check it". The text the person typed is **not** printed (it may contain names).
   2. *Dates and amounts you confirmed:* the exact date, the notice end date and the amount, only if the person entered them. If the deadline was computed without a confirmed date, the sheet says "date not confirmed".
   3. *Deadline:* `d.deadline.headline` and `last_day`, copied from the answer, which comes from `backend/deadlines.py`.
   4. *Agency and office:* the agency name and the verified office for the state (from `agencies.json`), or "office not verified for your state yet" (R3.8).
   5. *Documents to bring:* `d.evidence` (or `d.checklist`).
   6. *Sources:* each cited fact ID with its title and source link from `d.sources`, and the rights text exactly as shown (R3.6).
   7. *For you to write in by hand:* `[NAME]`, `[IC NUMBER]`, `[ADDRESS]`, `[PHONE]` lines.
   Footer: date printed and the disclaimer.
4. **Four languages.** Labels come from the page's `UI` table (a new `sheet*` group in en, ms, zh, ta); the content is the answer's own text.
5. **Neutral file name.** `document.title` is set to the same title for the letter and the sheet before printing and restored on `afterprint`, because the browser uses it as the PDF file name.

**Tests:** `tests/test_sheet.py` runs `buildSheet` in Node on sample answers (the existing `frontend/demo/*.json` are real recorded answers) and checks: the section order; no text typed by the person appears; only entered dates and amounts appear; the deadline equals `d.deadline`; sources equal `d.sources`; placeholders present; the no-office sentence; no network call (the function does not call `fetch`); four-language labels.

## 6. Language and privacy

- Every string added exists in `en`, `ms`, `zh`, `ta` and is added to `tests/test_zh_ta.py`. zh and ta are marked machine-translated until a native speaker has reviewed them.
- No new log field and no stored data. The existing privacy proof (`tools/privacy_check.py`, `tests/test_privacy_proof.py`) must keep passing; `test_emergency_privacy.py` extends the same canary idea to the new code paths.
- The sheet, the Quick exit and the Legal Aid card run in the browser only. The emergency block is computed from the request text in memory and is not recorded.

## 7. Cost and AWS (checklist C3): confirmed

| Change | Bedrock calls | New or always-on AWS resource | Cost |
| --- | --- | --- | --- |
| R1 detector and block | **0.** The detector is regular expressions in the Lambda that already runs. | None. `danger.json` ships inside the existing Lambda package. | A few milliseconds of existing Lambda time per request. |
| R4 Quick exit | 0 | None | 0 |
| R2 Legal Aid | 0 | None. Data files and generated pages only. | 0 |
| R3 sheet | 0 | None | 0 |

`infra/template.yaml` is **not** changed by R1 to R4. No alarm, no function, no bucket, no parameter is added, so nothing bills by the hour (C3) and the
daily call cap is not affected. The response grows by about 0.5 KB for the block (limit 2 KB).

## 8. Decisions and alternatives

| Decision | Chosen | Alternatives | Why |
| --- | --- | --- | --- |
| How the page gets the list | Generated JSON block inside `index.html`, checked in CI | `fetch('data/danger.json')`; a separate `.js` file | A safety feature must not depend on a fetch that can fail offline. A generated, committed block needs no build step on deploy and follows the `learn/` and README-table pattern. |
| Language of patterns | One list per language, all applied to every text | Detect the language first | People mix languages in one message. |
| Misspellings | Explicit variants plus single-letter joining | Fuzzy matching | Predictable, testable, no false alarms from fuzzy matches. |
| Where the server adds the block | One wrapper around the handler | In each branch of the handler | One place cannot miss a failure path. |
| 15999 | Family and child cases only (brief) | Any abuse word | Brief says so; sexual harassment at work is not a family case. |
| 997 text | Only what SCAM-1 and SCAM-3 state | Keep today's text | Today's text says "997 is not a police report", which no verified fact states. |
| Quick exit position | Fixed, on three flows and the SOS panel | Always on every screen | Brief names the flows; open question 5 asks whether to widen. |
| Sheet content | Structured fields and the AI summary, never the typed text | Include the typed text | Typed text may hold names, IC numbers and addresses (placeholders only). |
| Legal Aid for a state with no office | Say so and keep today's link | Show the nearest state | Showing a far office as local sends a person to the wrong place. |

## 9. Risks

- **Directory data is the critical path** (R2): nothing is verified yet. The code ships honest gaps; the demo may show fewer offices than hoped.
- **Numbers 999 and 15999 have no verified source yet.** R1.8 blocks release until each has an official page and date (task 1.1).
- **997 wording changes.** Dropping "997 is not a police report" follows the facts, but the sources disagree; re-read the official pages first (`KIRO_feedback.md` 4.4).
- **False alarms.** More phrases raise more boxes. The quiet cases are tests, and a box is informational: it never blocks the answer.
- **Machine-translated Chinese and Tamil** drafts are unreviewed (labelled).
- **Overlap with the old spec** `emergency-and-ai-safety` and the coming "security hardening" spec on `app.py`, `telegram.py` and `index.html`: merge this spec first, then rebase the second.
- **Page size.** The list adds about 10 to 20 KB to `index.html` (the page is already large); measured in task 1.2.
- **A sheet can look official.** It says it is not legal advice and that the summary is written by AI (R3.2, disclaimer).

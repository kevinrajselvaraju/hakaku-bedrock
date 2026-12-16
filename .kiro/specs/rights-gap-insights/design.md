# Design: Rights-gap insights

Implements `requirements.md` (R1 to R4). Read against `main` at `bffb392`. **Draft for team review: no code until approval.**

## 1. Overview

```mermaid
flowchart LR
    A["app.finish()<br/>answer settled"] -->|"no cited fact"| B["print rights_gap<br/>area + language"]
    B --> C[(CloudWatch logs<br/>7 days)]
    C --> D["stats.py: query 'gaps'<br/>count by area"]
    D --> E["build(): keep cells >= 10<br/>no total"]
    E --> F[(stats.json<br/>site bucket)]
    F --> G["impact.html<br/>bars + note, 4 languages"]
```

No new resource, no new permission, no new Bedrock call. The web, stream and Telegram functions all end in `app.finish()`, and
`LOG_GROUPS` of the stats function already holds all three log groups.

## 2. The log line (R1)

### 2.1 Where

In `app.finish()`, directly after the existing `analysed` print (about line 731 of `backend/app.py`), where `data["area"]` is final
(`finish()` may change `other` to `work` for a dismissal story) and `data["sources"]` and `lang` are known:

```python
    if not data["sources"] and not ctx.get("smoke"):
        print(json.dumps({"event": "rights_gap", "area": data["area"], "language": lang}))
```

Notes:

- The condition is `sources` empty, not `not_covered`. `not_covered` is `area == "other" and not cited`, so it can only be true in area `other`.
  Land in Peninsular Malaysia (prompt rule 10d) returns area `land`, no citation and `not_covered` false. That is the case this spec exists to count.
- The smoke test is skipped for the same reason `analysed_smoke` has its own name: the deploy check must not move the public figures.
- `finish()` is the only caller path for answers on all channels (`app.handler`, `stream_app`, `telegram.reply_for`), so one answer is one line.
  `/followup` has its own handler and logs its own `followup` line; it is not counted (R1.4).
- `area` passes through `one_of(..., OUT_AREAS, "other")` in `clean()`, and `lang` through `one_of(..., LANG_NAME, "en")` in `prepare()`.
  Both are therefore from fixed lists, never free text. The line reads no request field and no model text.

### 2.2 Why the privacy test needs no exemption

`log_problems()` in `tests/test_privacy_proof.py` reads the code of every `print(json.dumps(...))` and fails on any private field. The new line
uses only `data["area"]` and `lang`, as the `analysed` line already does.

### 2.3 What the line can reveal

Same as today: that someone, at a time (the log timestamp), asked about an area the app could not answer. It carries less than `analysed`
(no issue type, no process id, no deadline). It is deleted after 7 days. `docs/PRIVACY_PROOF.md` section 4 already says a log line can say that
someone asked about a sensitive topic; the new line adds one sentence there (R4.3).

## 3. The query and the threshold (R2)

### 3.1 `stats.py`

```python
MIN_GAP_COUNT = 10   # an area with fewer gap events in the window is never published

QUERIES["gaps"] = 'filter event="rights_gap" | stats count(*) as n by area as key'
```

`build()` keeps only the cells that pass:

```python
"gaps": {area: n for area, n in found.get("gaps", {}).items() if n >= MIN_GAP_COUNT},
```

- **The file is the guard.** The threshold is applied before `put_object`, so a count under 10 never reaches the public bucket. The page repeats the check only as a second line of defence.
- **No total, no remainder.** If the file held "17 gaps in all" and the visible cells summed to 17, a reader could not learn the hidden ones; but a total of 25 against visible cells of 12 and 10 would reveal 3 hidden. So the file never holds a total, a count for hidden cells or an "other areas" bucket.
- `found.get("gaps", {})` means an older `found` dictionary, or a run where this query failed, gives `{}`.

### 3.2 One failed query must not stop the others

Today `handler()` runs the queries in a dictionary comprehension, so one `RuntimeError` stops the whole job and no `stats.json` is written. For
this new query only, the handler catches the exception and uses `{}`:

```python
try:
    found["gaps"] = counts(logs, groups, QUERIES["gaps"], start_s, end_s)
except Exception as e:  # noqa: BLE001 - the other figures must still be published; type only
    print(json.dumps({"event": "stats_gap_query_error", "error": type(e).__name__}))
    found["gaps"] = {}
```

The other queries are unchanged. (Making all queries tolerant is a wider change and is out of scope.)

### 3.3 Limit that cannot be removed

The window is 7 days and the file is rewritten every day. Someone who saves every day's file can subtract the day that left the window from the day
that entered it, and learn a daily difference, for a cell that is shown. That reveals a count, never a person or a word, and only for areas that
already reached 10. Accepted and stated on the page ("anonymous counts"). A cell that is hidden never appears in any file.

## 4. The page (R3)

### 4.1 Markup

In `frontend/impact.html`, inside `#charts`, after "Top topics":

```html
<section id="gapsec"><h2 data-t="gaps"></h2><div id="gaps"></div><p class="small" data-t="gapNote"></p></section>
```

### 4.2 Script

```js
var MIN_GAP=10;   // the same number as MIN_GAP_COUNT in backend/stats.py
// Cells of 10 or more only; the file already omits the others.
function gapRows(values){var o={};Object.keys(values||{}).forEach(function(k){var n=+values[k];if(n>=MIN_GAP)o[k]=n});return o}
```

In `draw()`, after the `areas` bars:

```js
var g=gapRows(data.gaps);
if(Object.keys(g).length)bars('gaps',g,t.area,t.gaps);else $('gaps').textContent=t.gapNone;
```

`bars()` already sorts largest first, shows the top 6 and writes the accessible label. Area names come from `T[lang].area`, which has all 12.
`gapRows` is a pure function, so the test (section 6) can run it on its own. A `stats.json` without `gaps` (written before this change) gives `{}`
and the "nothing is shown yet" line.

### 4.3 Text

New keys in each of the four language blocks of `T` (`gaps`, `gapNote`, `gapNone`). English is final; ms, zh and ta are machine-translated drafts for native review.

| Key | en | ms |
| --- | --- | --- |
| `gaps` | Questions we could not answer yet, by area | Soalan yang belum dapat kami jawab, mengikut bidang |
| `gapNote` | These are anonymous counts. They help show where the law base needs to grow. Nothing anyone typed is stored or counted, and areas with fewer than 10 questions in the last 7 days are not shown. | Ini ialah kiraan tanpa nama. Ia membantu menunjukkan di mana asas undang-undang perlu dikembangkan. Apa yang ditaip tidak disimpan atau dikira, dan bidang dengan kurang daripada 10 soalan dalam 7 hari lepas tidak dipaparkan. |
| `gapNone` | No area has reached 10 questions yet, so nothing is shown. | Belum ada bidang yang mencapai 10 soalan, jadi tiada apa yang dipaparkan. |

| Key | zh | ta |
| --- | --- | --- |
| `gaps` | 我们暂时无法回答的问题（按领域） | இன்னும் எங்களால் பதிலளிக்க முடியாத கேள்விகள், துறை வாரியாக |
| `gapNote` | 这些是匿名计数，有助于显示法律资料库需要在哪些方面扩充。任何人输入的内容都不会被保存或计数。过去 7 天内少于 10 个问题的领域不会显示。 | இவை பெயரற்ற எண்ணிக்கைகள். சட்டத் தரவுத்தளம் எங்கு விரிவடைய வேண்டும் என்பதைக் காட்ட இவை உதவுகின்றன. யாரும் தட்டச்சு செய்தவை சேமிக்கப்படவோ எண்ணப்படவோ இல்லை. கடந்த 7 நாட்களில் 10-க்கும் குறைவான கேள்விகள் உள்ள துறைகள் காட்டப்படுவதில்லை. |
| `gapNone` | 目前没有领域达到 10 个问题，因此不显示任何内容。 | எந்தத் துறையும் இன்னும் 10 கேள்விகளை எட்டவில்லை, எனவே எதுவும் காட்டப்படவில்லை. |

The page already calls areas "topics" in the "Top topics" heading; the heading here uses "area" as the request does. If the team prefers one word, change both.

## 5. Documents (R4.3)

One sentence, in the places that list what logs keep:

- `docs/PRIVACY_PROOF.md` section 4: "When the app cannot give a verified answer, one extra line holds only the area and the language."
- `frontend/privacy.html`, English, Malay, Chinese and Tamil blocks, in the logs bullet. (The Telegram bullet says "technical details only" and needs no change.)
- `README.md` privacy lines, same sentence. `tests/test_readme.py` and `tests/test_privacy_wording.py` must still pass.

## 6. Tests

| Test | Proves |
| --- | --- |
| `tests/test_impact.py` (extended) `test_gap_line_holds_only_event_area_language` | Run `finish()` on an uncited answer whose every text field is `SECRET-TEXT`: the printed gap line parses to exactly `{"event","area","language"}`, `SECRET` is not in the output, and the line for a land answer has area `land` |
| `tests/test_impact.py` `test_no_gap_line_for_cited_smoke_or_followup` | A cited answer, a smoke answer and a `/followup` call print no `rights_gap` line; one uncited answer prints exactly one |
| `tests/test_impact.py` `test_gap_line_after_area_is_settled` | A dismissal story with no citation logs area `work`, not `other` |
| `tests/test_impact.py` `test_gap_threshold` | `build()` with `{"work": 9, "land": 10, "scam": 25}` keeps `land` and `scam`, drops `work`; 9 is hidden, 10 is shown; the file has no key holding a total or a remainder; empty and missing `gaps` give `{}` |
| `tests/test_impact.py` `test_gap_query_failure_still_writes_the_rest` | A fake logs client that fails only the `gaps` query: `handler()` still writes `stats.json` with `gaps == {}` and the other figures |
| `tests/test_impact_gaps_page.py` (new, Node, skipped if `node` is missing, as in `test_budget_calendar.py`) | `gapRows({"work": 9, "land": 10})` returns only `land`; a string or negative value is dropped; `MIN_GAP` in the page equals `MIN_GAP_COUNT` read from `stats.py` |
| `tests/test_zh_ta.py` (extended) | the three new keys exist in all four blocks and none is empty or the English text in zh/ta |
| `tests/test_privacy_proof.py` | unchanged; passes with the new `print` (R1.6) |
| `tests/test_privacy_wording.py`, `test_readme.py` | the new sentence is present and the wording checks pass |

Run after each task: `python -m unittest discover -s tests -v`, `ruff check backend tests`, `html-validate "frontend/**/*.html"`, `python kiro-audit/run_all.py` (no audit worse).

## 7. Alternatives considered

| Option | Why not |
| --- | --- |
| Log on `not_covered` only | Always area `other`; the chart would have one bar (open question 1) |
| Add `gap: true` to the `analysed` line | Changes an existing line other queries read; the request asks for one extra event |
| Publish all counts and hide small ones only on the page | The public bucket would still hold the small counts |
| Publish a total and "other areas" | A total minus the shown cells reveals the hidden ones |
| Count in a table (DynamoDB) | A new data store and a privacy page change, for something logs already give |
| Longer window for this chart | Logs live 7 days; a longer window needs a longer promise on the privacy page |

## 8. Risks

- **Slow to appear.** With a small pilot most areas will stay under 10 for weeks. The "nothing is shown yet" line says so honestly (open question 4).
- **Model failures counted as gaps.** See open question 2. The page wording is about the person's experience, not a claim about the law.
- **Real rate unknown.** The 22 recorded answers all cite facts, so there is no measured rate; the first week of the pilot gives one.
- **Merge conflicts** are small: `app.py` (3 lines near `finish()`), `stats.py`, `impact.html`, `privacy.html`.

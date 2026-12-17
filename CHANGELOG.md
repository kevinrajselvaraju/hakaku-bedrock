# What changed since 7 December

**From** the version of 7 December, 16:18 ([`3604cb8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/3604cb8)) **to** 17 December, 01:10 ([`4877a98`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4877a98), what is on `main`), plus the waiting screen and language fix of 17 December (section 10, [#234](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/234)). Times are Malaysia time.
**Proof:** [see every changed line on GitHub](https://github.com/kevinrajselvaraju/hakaku-bedrock/compare/3604cb8...4877a98) · 33 merged pull requests · 104 commits · 141 files changed, 12494 insertions(+), 944 deletions(-)

## At a glance
| | 7 December | 16 December | 17 December |
| --- | --- | --- | --- |
| Emergency numbers while typing | None | **999, 15999 and 997**, in four languages | 19 more phrasings caught |
| Emergency numbers in Telegram | None | None | **Shown first** when the message calls for them |
| SOS button | None | **Call 999, or send your location** by WhatsApp or email | same |
| AI models | Claude Haiku 4.5, backup Nova 2 Lite | **Claude Haiku 5.5**, then Nova 2 Lite, then GPT-6 Luna | same |
| List-price cost per question (our measurement) | about US$0.022 | **about US$0.003** | same |
| If a model declines a request | The backup model was asked | **No other model is asked** | same |
| Over-long message | Cut without saying so | **Refused with a clear message** | same |
| Very deeply nested request | Could crash on Python 3.11 (the live function runs 3.12, which coped) | same | **Refused with HTTP 400 on every version** |
| Answer the model packed into one field | Person told "blocked" | same | **Read back and shown** |
| While waiting for an answer | Small spinner | same | **"Analysing" screen with four stages, a bar and Cancel** (section 10) |
| Language changed after an answer | Only the page labels changed | same | **The answer is asked again in the new language** (section 10) |
| Server logs kept | 30 days | **7 days** | same |
| Lambda memory (main function) | 512 MB | 1024 MB | same |
| Alarm emails | Alarms emailed nobody | **Three alarms email the team** (test email received) | same |
| Spending alert | None | **Budget USD 35**, alerts at 50, 75 and 90% | same |
| Privacy evidence | None | None | **Dated proof**, first live check passed 16 Dec 20:52 |
| Automated tests | 606 | 616 | **849** |
| Evaluation cases run on the real AI | 63 | 63 | **183** |
| Evaluation: passed | 98.4% | 98.4% | 97.8% (179 of 183) |
| Evaluation: answers with a source | 100.0% | 98.3% | 98.8% |
| Evaluation: average answer time | 8.8 s | 8.4 s | 8.6 s (slowest 12.0 s) |
| Human-scenario tests (stand-in AI, offline) | None | None | **58 scenarios** |
| Named version to roll back to | None | `v1.0-lock` | `v1.0-lock` (now behind the live site) |

The 17 December evaluation ran through the app's own handler on a laptop, **without the safety filter** that the live app uses. The 16 December evaluation was run before that afternoon's last backend changes. Cost: [model-choice.md](docs/model-choice.md). Settings: [aws-settings.md](docs/evidence/aws-settings.md). Tests: [test-results.md](docs/evidence/test-results.md).

## 1. Help when someone is in danger
<img src="docs/changes/abuse.jpg" alt="Husband hits me: no warning on 7 December, 999 and 15999 on 16 December" width="620">

- 999, 997 and 15999 appear as the person types, before anything is sent · [#202](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/202) · [`5d60184`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5d60184) 16 Dec 10:30, [`4798ca0`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4798ca0) 16 Dec 10:35, [`887e053`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/887e053) 16 Dec 10:46
- Many more danger words in all four languages · [#202](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/202) · [`188e03d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/188e03d) 16 Dec 10:38
- Further phrases added after a second reviewer's test, including self-harm and money sent to scammers · [#208](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/208) · [`233938e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/233938e) 16 Dec 15:07

<img src="docs/changes/selfharm.jpg" alt="Ending it all: no warning on 7 December, 999 on 16 December" width="620">

## 2. SOS button
- One tap to call 999, or to send a ready message with a map link. The person presses send; nothing goes to our server · [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · [`4876997`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4876997) 16 Dec 15:14, [`a181f08`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a181f08) 16 Dec 15:27

<img src="docs/changes/sos.jpg" alt="SOS panel" width="300">

## 3. Safer AI
- Abuse victims' own stories are no longer refused: the guardrail reads only their words, and two topics that blocked them were removed (one remains, plus the model's own refusals) · [#204](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/204) · [`ac82615`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ac82615) 16 Dec 11:55, [`d0a8d8b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d0a8d8b) 16 Dec 12:49
- A backup model never answers after another model declined · [#212](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/212) · [`b3292d8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b3292d8) 16 Dec 15:49
- Every screen with an answer says the AI may be wrong · [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · [`392836d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/392836d) 16 Dec 15:45

## 4. Better model, lower cost, keeps answering
<img src="docs/changes/trust.jpg" alt="Transparency page: Claude Haiku 4.5 on 7 December, Claude Haiku 5.5 on 16 December" width="620">

- Claude Haiku 5.5 with two backups from other model families, for when a model cannot be reached · [#206](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/206) · [`74cd6cf`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/74cd6cf) 16 Dec 13:57, [`67ef22d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/67ef22d) 16 Dec 14:03
- The Transparency page shows why, with token use and cost per model · [#208](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/208) · [`69163e2`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/69163e2) 16 Dec 14:28, [`709e2e0`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/709e2e0) 16 Dec 14:33

## 5. Clearer for the person using it
<img src="docs/changes/long.jpg" alt="Over-long message: silently cut on 7 December, clear message on 16 December" width="620">

- Over-long text is refused with a message instead of being cut · [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · [`614fade`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/614fade) 16 Dec 15:34
- An uploaded photo, PDF or Word file shows the words read, to check before use · [#206](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/206) · [`a22bb42`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a22bb42) 16 Dec 13:06, [`d1484da`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d1484da) 16 Dec 13:40
- Correct deadline cards: no false dismissal deadline, no bank-scam card for a moneylender · [#204](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/204) · [`d0a8d8b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d0a8d8b) 16 Dec 12:49, [`957fb8c`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/957fb8c) 16 Dec 12:55
- Faster first load and better readability on the home page · [#200](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/200) · [`0625f2a`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/0625f2a) 16 Dec 10:19
- Follow-up question no longer hidden under the top menu on phones · [#208](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/208) · [`233938e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/233938e) 16 Dec 15:07

<img src="docs/changes/home.jpg" alt="Home page on a phone" width="620">

<img src="docs/changes/answer.jpg" alt="Answer with the deadline countdown" width="620">

## 6. Privacy and operations
- Server logs kept 7 days instead of 30 · [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · [`614fade`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/614fade) 16 Dec 15:34
- Quick exit (added 16 December) erases the saved answer. The button was later removed for the SOS button; Esc three times still leaves the page · [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · [`d0a8d8b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d0a8d8b) 16 Dec 12:49, [`a181f08`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a181f08) 16 Dec 15:27

## 7. Steadier answers (17 December)
- A very deeply nested request now gets HTTP 400 on every Python version. Before, it could crash the function on Python 3.11 (the live function runs 3.12, where it coped), which turned the main branch's checks red until this fix; five known gaps in the tests were closed · [#232](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/232) · [`68046b5`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/68046b5) 17 Dec 00:53
- An answer the model packed into a single field is read back and shown, instead of telling the person it was "blocked". One rider question failed about 2 times in 5 before and answered 12 of 12 after · [#232](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/232) · [`33a5931`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/33a5931) 17 Dec 00:38
- Telegram replies begin with the same emergency notes as the page (999, 15999, 997) when the message calls for them. Not yet tried on the live bot · [#232](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/232) · [`d2c17e4`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d2c17e4) 17 Dec 00:40
- The page shows the emergency box for 19 more phrasings it used to miss · [#223](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/223) · [`fe15682`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/fe15682) 16 Dec 21:06

## 8. Proof you can check
- **Privacy proof** with a dated history: what can store data, log retention, no Bedrock logging, a canary check · [#221](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/221) · [`bdbfa06`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/bdbfa06), [`9c7e74b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9c7e74b) 16 Dec 20:54. See [PRIVACY_PROOF.md](docs/PRIVACY_PROOF.md).
- **58 human scenarios** (a person describing a real situation over one or more turns), run offline with a stand-in AI · [#219](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/219) · [`5bc2dba`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5bc2dba) 16 Dec 20:31
- **Evaluation grew from 63 to 183 cases**: 20 Chinese and Tamil cases · [#225](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/225) · [`caf8827`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/caf8827); 100 more · [#233](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/233) · [`a98e350`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a98e350). The 183-case run passed 179. The four failures: two answers contain the word "guaranteed" (in the one we could reproduce, the answer says money back is **not** guaranteed, so the check is probably too blunt, not the answer), one Tamil answer had no source, one Tamil question was blocked. See [evals/report.md](evals/report.md).
- **300 more cases are written and not yet run** on the AI: [#230](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/230) (100) and [#231](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/231) (200). They are not counted anywhere on the site.
- The Transparency page no longer names the model or the run date (removed on purpose), and shows the slowest answer and results by language · [#225](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/225) · [`42a73e7`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/42a73e7) 16 Dec 21:55
- Checklist review, baseline and before-and-after evidence · [#216](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/216), [#217](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/217)

## 9. Specs for the next improvements (written, not built)
Four Kiro specs, each with requirements, design and tasks: emergency help on every channel ([#218](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/218)), safe handoff ([#222](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/222), [#224](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/224)), input and output hardening ([#227](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/227)), rights-gap insights ([#228](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/228), [#229](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/229)), and the steering files ([#220](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/220)). **No task in them is ticked yet.**

## 10. Waiting screen and language fix (17 December)
- **A waiting screen that shows it is working.** The button changes to "Analysing…", the page scrolls to a blue and gold panel with two glowing rings, a four-stage track (reading, law check, deadline, writing), a progress bar, a tip and a **Cancel** button. In four languages. The old spinner shared its style with the grey placeholder blocks, so those looked broken; that is fixed and a test guards it. Motion is off for people who ask their device for less · [`590d23b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/590d23b) [#234](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/234). Both are live, including the blue and gold design
- **Changing the language after an answer now changes the answer.** Before, only the page labels changed. Now the page asks again in the new language (one extra analysis, about US$0.003). Clicking languages quickly ends on the last one chosen with one extra call · [`590d23b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/590d23b)

## Still open on 17 December
- The safety filter's "evading the law" topic blocks some people who say they do not want to involve the police (4 of 13 test messages, including a domestic violence victim). Rewording it did not help; the next test is removing it and measuring.
- Web answers do not carry 999 from the server (only Telegram does); Legal Aid has no verified office in our data; no one-tap Quick exit button; the letter is still a short draft.
- Chinese and Tamil text is machine-translated and not reviewed by a native speaker. No lawyer has reviewed the facts.

## 11. More testing (17 December)
- Human scenarios grew from 58 to **118**: 60 new situations, 15 in each language, more gig, police, privacy, land, housing and harassment cases. Offline with a stand-in AI, **112 of 124 turns passed**. They found real gaps, not fixed yet: the web answer does not return 999 or 15999 (the page shows boxes while typing); the page shows no scam box for a Malay "love scam" message and no 15999 for an English or Tamil family threat. Chinese and Tamil scenario text is not reviewed by a native speaker.
- Automated tests grew from 849 to **1,094**: deadline boundary dates (month ends, year ends, leap days) in four languages, masking of IC, phone, card, account and email, input limits, and a check that no scenario's words reach the logs.

## 12. A formal letter, and the daily limit (17 December)
- The draft letter is now a formal letter with numbered paragraphs, a respectful opening and close, a lettered request with a reply date, and enclosures, in English and Malay. The app builds it from a template; the AI adds at most one short paragraph of what happened, and the law paragraph is built from the facts the answer cites. The law paragraph names only the Act and section. Chinese and Tamil users get the Malay letter with a note. The person fills the blanks. No send-by-email button yet. The Malay is not yet proofread.
- The live app refused everyone for a while: it had reached its limit of 200 calls in 24 hours. The limit is now 600.

## 13. Telegram bot removed (17 December)
- The Telegram bot was never switched on (no token was set up and it had no calls), so its code, webhook, settings, privacy-page section, 6 scenarios and tests are gone. Counts are now **112 human scenarios** (107 of 118 turns passed) and **1,094 automated tests** by the end of the day. Earlier entries below still describe it as it was.

## 14. The 300 extra cases, run (17 December)
- Run with the live safety filter: **227 of 300 passed (76%)**, against 179 of 183 on the main set. Shown separately on the Trust page and in the README. Not all failures are reviewed.

## 15. Emergency numbers move to after the answer (17 December)
- The 999, 15999 and 997 boxes no longer appear while someone types. After they press the button, if their words match the emergency word lists, a red "Call first" block at the top of the deadline card shows the number and what to say on the call, in four languages (zh and ta machine-translated). The words are still checked only on the page.

## 16. Printing the letter on a phone (17 December)
- The PDF button printed the whole web page on phones. It now opens the letter in its own small page and prints that, with two fallbacks (a hidden frame, then the old way). Not tested on a real phone yet.

## 17. Abuse victims are no longer refused (17 December)
- The filter's last denied topic, "evading the law", refused people who wrote that they did not want the police, including domestic violence victims. It is removed and live: five such messages are all answered. The prompt-attack and personal-data filters stay. Requests to hide a crime or drugs are now refused by the AI's instructions, not by the filter.

## Removed or changed on purpose
- Two of the three guardrail topics, because they blocked victims describing what happened to them.
- The on-screen quick-exit button, replaced by SOS. On a phone there is now no one-tap way to hide the page.
- A budget resource in the template that this region does not support; the budget is set up separately.
- The "Which AI model answers" section and the run date and model box on the Transparency page, so that the page does not look like a promise about one model.

## Complete history
Every merge into `main` since the 7 December version, oldest first, with every commit in it.

### 16 Dec 10:20 · Pull request [#200](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/200) · merge [`9b16a6b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9b16a6b)
6 files changed, 19 insertions(+), 10 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`0625f2a`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/0625f2a) | 16 Dec 10:19 | rajkevin111-cmd | Faster first load: fonts no longer block the page, offline cache answers after 3 s, Lambda memory 512 to 1024 MB |

### 16 Dec 12:23 · Pull request [#202](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/202) · merge [`2a6050f`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/2a6050f)
6 files changed, 114 insertions(+), 19 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`5d60184`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5d60184) | 16 Dec 10:30 | rajkevin111-cmd | Instant 999 danger notice while typing; quick-exit button; optional prompt caching |
| [`4798ca0`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4798ca0) | 16 Dec 10:35 | rajkevin111-cmd | Tap-to-call 999, and 997 for scams, in four languages |
| [`188e03d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/188e03d) | 16 Dec 10:38 | rajkevin111-cmd | Many more danger words in English, Malay, Chinese and Tamil |
| [`887e053`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/887e053) | 16 Dec 10:46 | rajkevin111-cmd | Talian Kasih 15999 button for abuse and neglect |
| [`ac82615`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ac82615) | 16 Dec 11:55 | rajkevin111-cmd | Fewer wrong refusals: the guardrail reads only the person's words; clearer message in four languages |

### 16 Dec 12:36 · Pull request [#201](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/201) · merge [`ffeb41f`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ffeb41f)
4 files changed, 233 insertions(+), 1 deletion(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`a5ba70a`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a5ba70a) | 07 Dec 10:58 | kishennaidu85-ops | Brighter, larger small print on the home page; clearer topic tiles |
| [`b249bd2`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b249bd2) | 07 Dec 11:16 | kishennaidu85-ops | Even spacing in the header; topic links look different from example tiles |
| [`96b438d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/96b438d) | 07 Dec 11:41 | kishennaidu85-ops | More readable topic pills |
| [`c451ca2`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/c451ca2) | 07 Dec 12:03 | kishennaidu85-ops | Panels behind the example tiles and topics |
| [`82da239`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/82da239) | 16 Dec 11:47 | Claude | Snapshot of the system prompt and a table of prompt tests |
| [`ac29db6`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ac29db6) | 16 Dec 11:50 | Claude | Recorded answers from before the prompt change |

### 16 Dec 12:40 · Pull request [#203](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/203) · merge [`4d63963`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4d63963)
2 files changed, 18 insertions(+), 3 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`995e288`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/995e288) | 16 Dec 12:39 | rajkevin111-cmd | Deployment fix: guardrail topic descriptions within the 200-character limit |

### 16 Dec 12:57 · Pull request [#204](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/204) · merge [`4a49b4c`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4a49b4c)
6 files changed, 28 insertions(+), 25 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`d0a8d8b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d0a8d8b) | 16 Dec 12:49 | rajkevin111-cmd | Abuse victims are no longer refused; quick exit erases the saved answer; no false dismissal deadline |
| [`957fb8c`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/957fb8c) | 16 Dec 12:55 | rajkevin111-cmd | No bank-scam deadline card on a moneylender answer |

### 16 Dec 13:09 · Pull request [#205](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/205) · merge [`0624dec`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/0624dec)
5 files changed, 43 insertions(+), 9 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`a22bb42`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a22bb42) | 16 Dec 13:06 | rajkevin111-cmd | Show what an uploaded file says before the person uses it |

### 16 Dec 14:19 · Pull request [#206](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/206) · merge [`4ed7d43`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4ed7d43)
20 files changed, 224 insertions(+), 159 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`d1484da`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d1484da) | 16 Dec 13:40 | rajkevin111-cmd | File upload shows only the words read |
| [`74cd6cf`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/74cd6cf) | 16 Dec 13:57 | rajkevin111-cmd | Claude Haiku 5.5 with two backup models, explained on the Transparency page |
| [`67ef22d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/67ef22d) | 16 Dec 14:03 | rajkevin111-cmd | Third model is GPT-6 Luna, from a different company; test run recorded |
| [`74e366a`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/74e366a) | 16 Dec 14:08 | rajkevin111-cmd | Deployment fix: remove a budget resource this region does not support |
| [`c977b19`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/c977b19) | 16 Dec 14:17 | rajkevin111-cmd | Record why this model was chosen and what the backups are |

### 16 Dec 14:59 · Pull request [#207](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/207) · merge [`cad7f60`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/cad7f60)
1 file changed, 151 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`e53facb`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/e53facb) | 16 Dec 14:58 | Kiro Agent | Stress-test report from a second reviewer |

### 16 Dec 15:09 · Pull request [#208](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/208) · merge [`d250808`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d250808)
7 files changed, 125 insertions(+), 14 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`69163e2`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/69163e2) | 16 Dec 14:28 | rajkevin111-cmd | Transparency page: why this model, with token use and cost per model |
| [`b08fcb9`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b08fcb9) | 16 Dec 14:30 | rajkevin111-cmd | Transparency page: model table uses the full width |
| [`709e2e0`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/709e2e0) | 16 Dec 14:33 | rajkevin111-cmd | Transparency page: one column, short points |
| [`233938e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/233938e) | 16 Dec 15:07 | rajkevin111-cmd | Emergency numbers appear for more ways of describing danger; follow-up question no longer hidden on phones |

### 16 Dec 15:29 · Pull request [#209](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/209) · merge [`9f4a77e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9f4a77e)
17 files changed, 1475 insertions(+), 104 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`7f907fa`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/7f907fa) | 16 Dec 15:23 | Kiro Agent | Second safety review with an offline audit suite |
| [`d86e719`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d86e719) | 16 Dec 15:24 | Kiro Agent | Danger-notice re-test after the fix |

### 16 Dec 15:44 · Pull request [#210](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/210) · merge [`e4336ed`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/e4336ed)
1 file changed, 51 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`931256b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/931256b) | 16 Dec 15:43 | Kiro Agent | Note on coverage gaps for drug questions |

### 16 Dec 15:47 · Pull request [#211](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/211) · merge [`b8af3e4`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b8af3e4)
25 files changed, 198 insertions(+), 42 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`4876997`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4876997) | 16 Dec 15:14 | rajkevin111-cmd | SOS button: call 999, or send your location by WhatsApp or email |
| [`a181f08`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a181f08) | 16 Dec 15:27 | rajkevin111-cmd | SOS panel follows the light and dark theme and keeps the location up to date; quick-exit button removed (Esc three times still works) |
| [`614fade`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/614fade) | 16 Dec 15:34 | rajkevin111-cmd | Over-long text is refused with a message instead of being cut; logs kept 7 days |
| [`392836d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/392836d) | 16 Dec 15:45 | rajkevin111-cmd | SOS sits above the answer bar; notice that AI answers may be wrong; screenshots from the live site |

### 16 Dec 15:55 · Pull request [#212](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/212) · merge [`4277c14`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4277c14)
6 files changed, 815 insertions(+), 715 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`b3292d8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b3292d8) | 16 Dec 15:49 | rajkevin111-cmd | A backup model can no longer answer after another model declined |
| [`c98a873`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/c98a873) | 16 Dec 15:54 | rajkevin111-cmd | README lists the 616 automated tests and what runs on every pull request |

### 16 Dec 15:59 · Pull request [#213](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/213) · merge [`61bf139`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/61bf139)
1 file changed, 1 insertion(+), 1 deletion(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`b1efed3`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b1efed3) | 16 Dec 15:57 | rajkevin111-cmd | Operations record: alarm email subscription confirmed |

### 16 Dec 16:07 · Pull request [#214](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/214) · merge [`b06e118`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/b06e118)
1 file changed, 2 insertions(+), 2 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`943a531`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/943a531) | 16 Dec 16:05 | rajkevin111-cmd | Operations record: test alarm email received; access removal date |

### 16 Dec 16:12 · Pull request [#215](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/215) · merge [`bda0ba9`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/bda0ba9)
6 files changed, 0 insertions(+), 0 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`be3847e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/be3847e) | 16 Dec 16:11 | rajkevin111-cmd | New README screenshots |

### 16 Dec 16:49 · Pull request [#216](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/216) · merge [`fe3c95d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/fe3c95d)
3 files changed, 289 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`12b221d`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/12b221d) | 16 Dec 08:45 | Kiro Agent | Add course checklist review (19 items) and audit 09 |

### 16 Dec 16:56 · Pull request [#217](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/217) · merge [`abf05d4`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/abf05d4)
18 files changed, 308 insertions(+), 1 deletion(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`77cdbe9`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/77cdbe9) | 16 Dec 16:32 | rajkevin111-cmd | Evidence: baseline of the first checklist review |
| [`f5da008`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/f5da008) | 16 Dec 16:34 | rajkevin111-cmd | Evidence: test results with GitHub checks and evaluation screenshots |
| [`5063555`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5063555) | 16 Dec 16:37 | rajkevin111-cmd | Evidence: the same four situations before and after |
| [`a4fec21`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a4fec21) | 16 Dec 16:49 | rajkevin111-cmd | CHANGELOG: what changed since 7 December, with pictures, timestamps and links |
| [`81fc5d5`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/81fc5d5) | 16 Dec 16:55 | rajkevin111-cmd | Repeat the three test uses after the last backend change, time on each picture |

### 16 Dec 20:12 · Pull request [#218](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/218) · merge [`ce30c2e`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ce30c2e)
3 files changed, 597 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`faf8ce6`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/faf8ce6) | 16 Dec 12:01 | Kiro Agent | Add Kiro spec: emergency help on every channel and an AI that holds up (Day 2 improvement) |

### 16 Dec 20:37 · Pull request [#219](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/219) · merge [`3566730`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/3566730)
9 files changed, 789 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`5bc2dba`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5bc2dba) | 16 Dec 20:31 | rajkevin111-cmd | Tests: real human scenarios (offline) and runner |

### 16 Dec 20:42 · Pull request [#220](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/220) · merge [`5a4711b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5a4711b)
3 files changed, 148 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`ab624a8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/ab624a8) | 16 Dec 12:40 | Kiro Agent | Add Kiro steering files: product, tech and structure |

### 16 Dec 20:58 · Pull request [#221](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/221) · merge [`e9f8fbd`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/e9f8fbd)
7 files changed, 714 insertions(+), 2 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`bdbfa06`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/bdbfa06) | 16 Dec 20:44 | rajkevin111-cmd | C5: privacy proof with dated history |
| [`9c7e74b`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9c7e74b) | 16 Dec 20:54 | rajkevin111-cmd | C5: first live privacy check, passed |

### 16 Dec 21:02 · Pull request [#222](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/222) · merge [`9f2b8e8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9f2b8e8)
3 files changed, 596 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`25ec7ed`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/25ec7ed) | 16 Dec 12:54 | Kiro Agent | Add Kiro spec: safe-handoff (Day 2 improvement, checklist O3) |

### 16 Dec 21:47 · Pull request [#223](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/223) · merge [`28fa0bc`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/28fa0bc)
3 files changed, 15 insertions(+), 11 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`fe15682`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/fe15682) | 16 Dec 21:06 | rajkevin111-cmd | S2: show the emergency box for 19 phrasings the page missed |

### 16 Dec 22:02 · Pull request [#224](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/224) · merge [`89bf2c7`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/89bf2c7)
3 files changed, 548 insertions(+), 519 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`9745fe1`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/9745fe1) | 16 Dec 13:50 | Kiro Agent | safe-handoff spec v2: rewrite to the R1 to R4 brief (draft for review) |

### 16 Dec 22:26 · Pull request [#225](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/225) · merge [`bffb392`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/bffb392)
9 files changed, 145 insertions(+), 191 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`42a73e7`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/42a73e7) | 16 Dec 21:55 | rajkevin111-cmd | Remove the 'Which AI model answers' section from the Transparency page |
| [`caf8827`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/caf8827) | 16 Dec 22:24 | rajkevin111-cmd | Add 20 Chinese and Tamil eval cases, publish the 83-case run, add two figures |

### 16 Dec 22:28 · Pull request [#227](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/227) · merge [`6dc7989`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/6dc7989)
3 files changed, 659 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`5010ebc`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/5010ebc) | 16 Dec 14:18 | Kiro Agent | input-output-hardening spec: requirements, design, tasks (draft for review, no code) |
| [`4f94753`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4f94753) | 16 Dec 14:21 | Kiro Agent | input-output-hardening spec: record team decisions (16 Dec 2026) |

### 16 Dec 22:36 · Pull request [#228](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/228) · merge [`1429ca7`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/1429ca7)
3 files changed, 357 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`71a75f6`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/71a75f6) | 16 Dec 14:30 | Kiro Agent | rights-gap-insights spec: requirements, design, tasks (draft for review, no code) |

### 16 Dec 22:47 · Pull request [#229](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/229) · merge [`4ab6eec`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4ab6eec)


| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`054fdf5`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/054fdf5) | 16 Dec 14:30 | Kiro Agent | rights-gap-insights spec: requirements, design, tasks (draft for review, no code) |

### 17 Dec 00:00 · Pull request [#230](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/230) · merge [`2b5b1e8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/2b5b1e8)
8 files changed, 1811 insertions(+), 2 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`f7dc0ea`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/f7dc0ea) | 16 Dec 15:48 | Kiro Agent | Add about 620 offline test cases and 100 evaluated cases |

### 17 Dec 00:46 · Pull request [#231](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/231) · merge [`1f3b2a8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/1f3b2a8)
10 files changed, 2610 insertions(+)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`6e879b3`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/6e879b3) | 16 Dec 16:41 | Kiro Agent | Add about 950 more offline test cases and 200 more evaluated cases, serious and extreme first |

### 17 Dec 00:57 · Pull request [#232](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/232) · merge [`27799ba`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/27799ba)
7 files changed, 105 insertions(+), 8 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`33a5931`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/33a5931) | 17 Dec 00:38 | rajkevin111-cmd | Read back an answer the model packed into one field, instead of telling the user it was blocked |
| [`d2c17e4`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/d2c17e4) | 17 Dec 00:40 | rajkevin111-cmd | S2: Telegram replies show the page's emergency notes |
| [`68046b5`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/68046b5) | 17 Dec 00:53 | rajkevin111-cmd | Return 400 for a very deeply nested request instead of crashing; drop the five known gaps it closes |

### 17 Dec 01:10 · Pull request [#233](https://github.com/kevinrajselvaraju/hakaku-bedrock/pull/233) · merge [`4877a98`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/4877a98)
5 files changed, 307 insertions(+), 107 deletions(-)

| Commit | Time | Author | What it did |
| --- | --- | --- | --- |
| [`a98e350`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/a98e350) | 17 Dec 01:07 | rajkevin111-cmd | Add 100 evaluation cases and publish the 183-case run |

## How to check this yourself
```
git log --first-parent 3604cb8..4877a98
git diff 3604cb8..4877a98
```
The "7 December" pictures are that version's page code (3604cb8) run on a laptop at phone size on 16 December with the same input as the current version. They are not photographs taken on 7 December. Four commits dated 7 December (`a5ba70a` to `c451ca2`) were written that day but merged on 16 December, so they are listed here.

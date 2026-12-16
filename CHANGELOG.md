# What changed since 7 December

**From** the version of 7 December, 16:18 ([`3604cb8`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/3604cb8)) **to** 16 December, 16:12 ([`bda0ba9`](https://github.com/kevinrajselvaraju/hakaku-bedrock/commit/bda0ba9)). Times are Malaysia time.
**Proof:** [see every changed line on GitHub](https://github.com/kevinrajselvaraju/hakaku-bedrock/compare/3604cb8...bda0ba9) · 16 merged pull requests · 38 commits · 75 files changed, 3323 insertions(+), 930 deletions(-)

## At a glance
| | 7 December | 16 December |
| --- | --- | --- |
| Emergency numbers while typing | None | **999, 15999 and 997**, in four languages |
| SOS button | None | **Call 999, or send your location** by WhatsApp or email |
| AI models | Claude Haiku 4.5, backup Nova 2 Lite | **Claude Haiku 5.5**, then Nova 2 Lite, then GPT-6 Luna |
| List-price cost per question (our measurement) | about US$0.022 | **about US$0.003** |
| If a model declines a request | The backup model was asked | **No other model is asked** |
| Over-long message | Cut without saying so | **Refused with a clear message** |
| Server logs kept | 30 days | **7 days** |
| Lambda memory (main function) | 512 MB | 1024 MB |
| Alarm emails | Alarms emailed nobody | **Three alarms email the team** (test email received) |
| Spending alert | None | **Budget USD 35**, alerts at 50, 75 and 90% |
| Automated tests | 606 | **616** |
| Evaluation, 63 cases: passed | 98.4% | 98.4% |
| Evaluation: answers with a source | 100.0% | 98.3% |
| Evaluation: average answer time | 8.8 s | 8.4 s |
| Named version to roll back to | None | `v1.0-lock` |

The 2026-12-16 evaluation was run before that afternoon's last backend changes. Cost: [model-choice.md](docs/model-choice.md). Settings: [aws-settings.md](docs/evidence/aws-settings.md). Tests: [test-results.md](docs/evidence/test-results.md).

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

## Removed or changed on purpose
- Two of the three guardrail topics, because they blocked victims describing what happened to them.
- The on-screen quick-exit button, replaced by SOS. On a phone there is now no one-tap way to hide the page.
- A budget resource in the template that this region does not support; the budget is set up separately.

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

## How to check this yourself
```
git log --first-parent 3604cb8..bda0ba9
git diff 3604cb8..bda0ba9
```
The "7 December" pictures are that version's page code (3604cb8) run on a laptop at phone size on 16 December with the same input as the current version. They are not photographs taken on 7 December. Four commits dated 7 December (`a5ba70a` to `c451ca2`) were written that day but merged on 16 December, so they are listed here.

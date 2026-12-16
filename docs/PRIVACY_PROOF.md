# Privacy proof: what happens to the words you type

Every claim below is marked **Proved in CI** (a test fails the build if it stops being true), **Checked on the live
account** (with a dated row in the history) or **Not checked**. A claim with no evidence is never marked as true.

## 1. What we promise

From [privacy.html](../frontend/privacy.html):

- "The app does not store what you type or attach."
- "Server logs hold technical details only, such as problem type, language, speed and size, for 7 days."
- "Your draft stays in your browser tab until you close it or start over."

From the [README](../README.md#privacy-and-security):

- "Nothing you type is stored. Logs hold counts and metadata only."

To be exact: "not stored" means **not stored by our servers**. Your own browser does hold your draft, as step 1 says.

## 2. What happens to your words, step by step

1. **Your browser.** What you type is kept in this tab's storage (`sessionStorage`) until you close the tab, start
   over or press Esc three times. If you press the keep button, one answer is also saved, encrypted, in this browser
   for 30 minutes. Only the language, theme and tour choices stay longer. The app sets no cookie. If you use voice
   typing, your browser's speech provider hears you.
2. **API Gateway** passes the request on. It has no access log and no request logging turned on.
3. **AWS Lambda** holds your words in memory while it answers. Before the AI step, the app hides identity card,
   phone, card and account numbers, email addresses, and the names and addresses it recognises. It will miss some.
4. **Amazon Bedrock** writes the answer. The models are `global.` inference profiles, so this step may run outside
   Malaysia. AWS states that Bedrock does not store or log prompts and completions and does not use them to train
   models: [AWS, Data protection in Amazon Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html).
   That is AWS's statement, not something we tested. Separately, an account can switch on "model invocation logging",
   which would save every prompt; our script checks that it is off.
5. **Logs** get counts and metadata only, and are deleted after 7 days.
6. **Telegram users:** your message and our reply pass through Telegram, which keeps your chat under its own policy.

The app has no database, and its servers send your words to nobody except Bedrock (and, for the bot, the reply back
to Telegram). Buttons you press yourself, such as WhatsApp sharing or SOS, send what you choose through your own apps.

## 3. How you can check it yourself

Run the tests with `python -m unittest discover -s tests -p "test_privacy_proof.py" -v`.
The tests are in [test_privacy_proof.py](../tests/test_privacy_proof.py).

| Claim | Evidence | Status |
|---|---|---|
| No database or queue can hold your words | `test_no_database_or_queue_can_hold_user_text` (only listed resource kinds in [template.yaml](../infra/template.yaml)) | Proved in CI |
| Only the statistics job can write a file, and only `stats.json` | `test_only_the_stats_job_can_write_a_file_and_only_stats_json` | Proved in CI |
| Logs are deleted after 7 days or less | `test_every_log_group_is_deleted_after_seven_days_or_less` | Proved in CI |
| The gateway and content network do not record requests | `test_the_gateway_and_cdn_do_not_record_requests` | Proved in CI (template) |
| No log line reads your words | `test_no_log_line_reads_a_private_field` (reads the code of every log line) | Proved in CI |
| A marker typed into every field is never printed or written | `TestCanaryNeverLeavesTheRequest` (real handlers, stand-in AI) | Proved in CI |
| No third-party script, font or image, and no cookie | `TestBrowser` | Proved in CI |
| The page connects only to itself and its API | `test_page_connects_only_to_itself_and_its_api_when_streaming_is_off` | Proved in CI |
| The live account matches all of the above | [`tools/privacy_check.py`](../tools/privacy_check.py) | Checked on the live account, 16 December 2026 |
| Bedrock model invocation logging is off | the same script | Checked on the live account, 16 December 2026 |
| A marker sent to the live app is not in the logs or the site bucket | the same script with `--canary` | Checked on the live account, 16 December 2026 |

To check the live account (needs your own AWS sign-in; the script only reads, apart from the one marked request):

    python tools/privacy_check.py --stack hakaku --region ap-southeast-5 --api <API_URL> --canary

## 4. What we do keep

Counts, so we can run the app within budget and show how it is used: the topic and type of problem, language,
whether a deadline applied, whether the consent box was ticked, whether a file was attached, the model used, token
counts and timing; yes or no feedback; and which button was pressed.

This means a log line can say that **someone at a certain time asked about a sensitive topic**, such as family
violence or an arrest. It holds no name, no words and no address, and it is deleted after 7 days
([KIRO_feedback.md](KIRO_feedback.md) raises the same point).

## 5. History of checks

[privacy-history.md](evidence/privacy-history.md): one row for each run, added by the script and never rewritten.
Latest: **16 December 2026, 20:52 MYT, passed.** Logs kept 7 days, model invocation logging off, the gateway not
recording requests, and a marked request sent to the live app was found 0 times in the logs and the site bucket.
The commit column names the copy the check ran from; it does not prove which commit is deployed.

## 6. Limits

- We cannot see inside Bedrock. What AWS and the model makers do there rests on AWS's published terms.
- The live search looks for one marker sent once, through the website's main request. It does not test file
  uploads, follow-ups or Telegram on the live account; those are tested in CI with a stand-in AI.
- Streaming is off by default. If it is turned on, the page is allowed to connect to any Lambda address in the
  region, not only ours, and a Lambda Web Adapter layer published by AWS handles those requests.
- We cannot see what your own browser extensions, keyboard, voice typing, WhatsApp or email provider do.

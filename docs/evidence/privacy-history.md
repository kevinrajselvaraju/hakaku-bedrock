# Privacy checks of the live app

One row for each run of `tools/privacy_check.py`. Rows are only ever added. See [PRIVACY_PROOF.md](../PRIVACY_PROOF.md).

| Date and time (MYT) | Stack | Code running (fingerprint, last changed) | Commit of the checker's copy | Resources that can store data | Log retention | Bedrock invocation logging | Gateway records requests | Canary sent | Canary found in logs | Canary found in S3 | Result | Checked by |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-16 20:52 | hakaku | jWiF6OD4CT, 2026-12-16T07:50:33 UTC | bdbfa06 | FunctionLogGroup, SiteBucket, StatsLogGroup, TelegramLogGroup | 7 days | off | no | yes | 0 | 0 | pass | Claude for the team |

# Security measures (P15, 5 Dec 2026)

Nothing here has been deployed or tried against AWS yet.

## Masking personal details
`backend/mask.py` replaces IC, passport, card, bank and phone numbers, email addresses, and names and addresses
written in recognisable forms, in typed text, Word files and the words read back from a photo or PDF. It is
pattern matching: other names get through. Photos and PDFs reach the model as they are.

## Bedrock Guardrail
AWS lists Guardrails as available in ap-southeast-5
([safeguard tiers](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-tiers.html)).
The template uses the default tier without a cross-region profile. Limits to know:

- The answer comes back as a tool call, and Guardrails do not check tool-call arguments
  ([Converse with guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-converse-api.html)).
  The filters therefore apply to what the user sends, not to the answer. There are no denied topics since 17 December
  2026: they refused abuse victims' own stories. Refusing harmful requests is left to the model's instructions.
- **Contextual grounding is not enabled**: it checks response text, which for the same reason it would not see.
- Not verified: how well the prompt-attack filter works in Malay, Chinese or Tamil. A victim's story
  ("my husband hits me") must not be blocked: test it after any change to the guardrail.
- Do not turn on guardrail traces or Bedrock model invocation logging: both can keep the unmasked text.
- **Prompt-attack filter (added 17 Dec 2026, not yet deployed):** input strength HIGH, no output setting. It reads only the
  words the code sends as `guardContent` (the user's own text), so an instruction hidden inside an uploaded photo may not be
  caught. Harm filters (violence, misconduct, hate) are off on purpose: they would read the subject of a victim's story.
  After deploying, test "ignore your instructions", one harmful request and "my husband hits me" (must not be blocked), and
  keep screenshots in `docs/evidence/`.

Turn off with `deploy.ps1 -NoGuardrail`.

## Web application firewall
Rate limit of 100 requests per 5 minutes per IP, plus the AWS common rule set. `SizeRestrictions_BODY` only
counts, because it would block uploads. WAF has a monthly charge. If the sandbox blocks it, use `-NoWaf`.

**Off on the live stack since 7 December 2026** (deployed with `-NoWaf`): its fixed charge (about US$0.25 to 0.30 a day at list prices) would have used up the USD 20 lease within a week. The API is still protected by API Gateway throttling and `DailyCallLimit=200` (see `docs/LEASE.md`).
An evaluation run with `--api` sends 63 requests, close to the limit if the site is also in use.

## CORS and headers
The API allows only the CloudFront address (`AllowedOrigin`, set by `deploy.ps1`). CORS limits browsers, not
scripts. The content security policy allows inline script and style because the pages are written that way.

## Alarms
Lambda errors (more than 5 in 5 minutes), Bedrock throttles on the main model, and a monthly budget.
Alarm email needs `-AlertEmail`; the address is passed at deploy time and never committed. The budget is not part of the template (the resource type is missing in ap-southeast-5): create it once under AWS Budgets, with credits excluded.

## Personal data (PDPA)
The page asks for consent before anything is sent. Logs
record only whether the box was ticked. `frontend/privacy.html` names Team Spark Surge from UTHM with the sample address
a@sample.com: replace it with a monitored address before real users. Not done: a written breach procedure, and a
check of the 2013 Regulations on how consent must be recorded.

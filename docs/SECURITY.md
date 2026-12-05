# Security measures (P15, 5 Dec 2026)

Nothing here has been deployed or tried against AWS yet.

## Masking personal numbers
`backend/mask.py` replaces IC numbers, phone numbers, email addresses and bank account numbers in typed text
before the model call, whether or not the guardrail is on. It does not see inside photos or PDFs, and it does
not hide names or addresses.

## Bedrock Guardrail
AWS lists Guardrails as available in ap-southeast-5
([safeguard tiers](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-tiers.html)).
The template uses the default tier without a cross-region profile. Limits to know:

- The answer comes back as a tool call, and Guardrails do not check tool-call arguments
  ([Converse with guardrails](https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails-use-converse-api.html)).
  The denied topics therefore apply to what the user sends, not to the answer.
- **Contextual grounding is not enabled**: it checks response text, which for the same reason it would not see.
- Not verified: how well the denied topics work in Malay, Chinese or Tamil, and whether a global model
  profile works with this guardrail. Test both after deploying, including a victim's story
  ("my husband hits me"), which must not be blocked.
- Do not turn on guardrail traces or Bedrock model invocation logging: both can keep the unmasked text.

Turn off with `deploy.ps1 -NoGuardrail`.

## Web application firewall
Rate limit of 100 requests per 5 minutes per IP, plus the AWS common rule set. `SizeRestrictions_BODY` only
counts, because it would block uploads. WAF has a monthly charge. If the sandbox blocks it, use `-NoWaf`.
An evaluation run with `--api` sends 63 requests, close to the limit if the site is also in use.

## CORS and headers
The API allows only the CloudFront address (`AllowedOrigin`, set by `deploy.ps1`). CORS limits browsers, not
scripts. The content security policy allows inline script and style because the pages are written that way.

## Alarms
Lambda errors (more than 5 in 5 minutes), Bedrock throttles on the main model, and a monthly budget.
Email and budget need `-AlertEmail`; the address is passed at deploy time and never committed.

## To do before judging
Replace `[CONTACT EMAIL]` / `[E-MEL HUBUNGAN]` in `frontend/privacy.html` with a team address.

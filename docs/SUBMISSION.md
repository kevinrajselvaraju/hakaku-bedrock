# HAK AKU – submission summary

Team Spark Surge, Universiti Tun Hussein Onn Malaysia (UTHM) · AWS CendekiAwan 2026 · GovTech & Social Impact
Live: https://d19uik703m3ers.cloudfront.net · Code: private GitHub repository (`kevinrajselvaraju/hakaku-bedrock`)

The live site runs an earlier build. The repository also has two later fixes that are not deployed: the chosen language is kept between pages, and the offline demo's sample dates follow the example's date.

Figures below were counted from the repository on 7 December 2026 (`frontend/data/laws.json` and the test run).

## The problem
Most people in Malaysia who are fired, cheated, arrested or not paid do not know which law applies, which agency to go to, or how little time they have. Deadlines are short (for example 60 days to file an unfair dismissal representation) and legal text is long. Free legal help exists (Jabatan Bantuan Guaman) but people do not know when to ask for it.

## What it does
A person types what happened, in their own words, in English, Bahasa Malaysia, Chinese or Tamil. HAK AKU returns, in about a screen:
- their rights, each with a link to the official source;
- a deadline countdown, worked out by plain code and not by the AI;
- an action plan, the agency to go to with verified office details by state, and the documents to bring;
- a draft letter or complaint and a WhatsApp summary they can send.

No account. Nothing the person types is stored. Topics we do not cover get an honest "not covered yet" and a pointer to Legal Aid.

## How it uses AWS
Amazon CloudFront and a private S3 bucket serve the site. Amazon API Gateway (throttled) calls an AWS Lambda function (Python 3.12) in `ap-southeast-5` (Malaysia). The function calls Amazon Bedrock: Claude Haiku 4.5, with Nova 2 Lite as a fallback, through Bedrock tool use so every answer has a fixed structure. Bedrock Guardrails are on. To fit the USD 20 sandbox budget, the live API is protected by API Gateway throttling and a daily cap of 200 calls to the main function instead of AWS WAF, which has a fixed daily charge (the template can turn it back on). The models run through global inference profiles, so the text may be processed outside Malaysia. The page says so before the person agrees to send anything. An optional Telegram bot uses the same code. The stack is one SAM template, deployed with short-lived SSO credentials only.

## How it stays honest
1. **Only verified law.** 1,976 verified entries across 174 topics and 204 Acts and official sources, each from official text (lom.agc.gov.my and agency pages) with an ID, a source link and a verified date. Anything not checked stays out of the prompt.
2. **A picking step keeps prompts small.** A short Bedrock call picks at most six topic files for each question, so a request carries about 6,000 to 11,000 tokens of law, not the whole library.
3. **Citations are checked in code.** Fact IDs the model cites are looked up in the verified set, and an unknown ID is dropped. A right with no source is marked as such on screen.
4. **Deadlines never come from the model.** `backend/deadlines.py` computes them.
5. **Tests.** 606 automated tests run on every pull request, including one that fails if a string is missing in any of the four languages.

## What we checked ourselves
On 6 December 2026 we ran 40 realistic questions (work, renting, consumer, police, family, housing, land, scams, privacy, harassment, in English and Malay) against the deployed code on Bedrock:
- the picker chose at least one expected law file for all 39 that returned an answer (the 40th is the bug below);
- no answer cited a fact outside the files that were picked;
- one question (a university expulsion) failed because the model correctly said "not covered" but left its rights list empty, and the code rejected that. It is fixed and tested.

This was our own check with questions we wrote. It is not a formal evaluation and we publish no accuracy score.

## Limits we state openly
- No lawyer has reviewed the legal facts.
- Chinese and Tamil text is machine-translated and has not been reviewed by a native speaker.
- On the learn pages only the words around the facts are translated; the legal facts stay in English, and office names show the official Malay name in Chinese and Tamil.
- Legal information only, not legal advice, and not an official government service. Sabah and Sarawak rules can differ and are covered only where we verified them.
- We have no user numbers to report. The impact page counts only anonymous feedback (yes or no, and the area), never text.
- Estimated cost is under US$0.02 per answer at list prices. This is an estimate from our test run, not a bill.

## What we would do next
Have a lawyer and native speakers review the facts and the zh and ta text; add more law only where real questions show a gap; run the formal evaluation in `evals/` and publish its report.

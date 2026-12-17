# HAK AKU: what law is missing, what is out of date, and what is not verified

Written 17 December 2026 by Kiro, from the repository at `main`. This is a study of the **law base itself** (`backend/facts/`,
the prompt rules, the deadline text, the process guides and the office directory). It does not repeat the safety audits in
`docs/KIRO_feedback.md`, and it does not add any law. The prioritised list of laws to add is in
[`KIRO_law_backlog.csv`](KIRO_law_backlog.csv), and the cases that find each gap are in `evals/cases_gaps.yaml`.

## Why the earlier cases did not show you what to add

A test case can only show a missing law when the model answers **without a citation**. My earlier cases, and the 183 cases in
`evals/cases.yaml`, mostly ask about topics that already have facts, so a pass says "the model can cite what exists". The team's
latest run passed 179 of 183 (97.8%). That number cannot tell you which Acts are absent, so it was the wrong test for your goal.
The gap cases in `evals/cases_gaps.yaml` are built the other way round: each one asks about a topic the fact files do not hold.

## What I could and could not check

| Could | Could not |
| --- | --- |
| Read every fact file, rule, process guide, deadline text and the office directory. | Read any official Act text. `lom.agc.gov.my`, `bnm.gov.my`, `malaysia.gov.my`, `ssm.com.my` and `jtksm.gov.my` all returned HTTP 403 to my fetcher. |
| Measure the law base (size, age, sources, admitted unknowns). | Verify any new law, section number or penalty. |
| Confirm by independent web sources that an Act or amendment exists. | Run the model: there are no AWS credentials here, so the gap cases are not run. |

Because of the 403s, **nothing in this report is a verified legal fact.** Items marked "confirmed" mean "an independent source
says the Act exists". Your own README says search snippets and law-firm blogs are leads only, and I have kept to that.

## A. Concern first: things that can leave a person with a wrong or empty answer

### A1. Most of the law base is old, and says so

| Measure | Result |
| --- | --- |
| Fact files built from reprints dated 2010 or earlier | **128 of 174** (74% of all facts: 1,460 of 1,976) |
| Files whose reprint year is 2006 | 122 |
| Files whose own "Not yet verified" list says the Act may have been amended | **152 of 174** (157 items) |
| Facts that state a prison term or fine | 96, of which **85 say "in this reprint"** |
| Facts that carry a doubt marker in their own text ("old", "not read", "in this reprint") | 210 |
| Source portal | 1,872 of 1,976 facts come from one site, `lom.agc.gov.my`, which the README warns can serve old reprints |

**A concrete example.** `communications_multimedia.md` serves the 2006 text of s.233 with a one-year prison term, and says the
Act "has been amended since". Independent sources (DataGuidance, AmCham, azmilaw, a CNA report) say the **Communications and
Multimedia (Amendment) Act 2025 (Act A1743) came into force on 11 February 2025 and raised penalties** for offensive content. The
app still serves the 2006 penalty. I could not read A1743 to say what the new penalty is.

**What to do.** Until each old file is re-read, stop giving penalty figures from facts marked "in this reprint". The prompt has no
general rule on penalties; adding one is a code-free safety step.

### A2. Serious situations with no law in the app

For a person who was raped, the app today returns (I ran the real answer path with a scripted "not covered" reply):

- "The verified facts do not cover sexual assault under the Penal Code."
- A deadline card that reads "No filing deadline is stated... Act early and keep your evidence."
- **No 999, no 15999, no police or hospital step anywhere in the answer.**

The code adds "999" only to domestic violence and "997" only to scams. Every other serious case depends on the model.
Missing entirely: rape and sexual assault, stalking, theft, robbery, house-breaking, hurt and extortion, bail, and the Financial
Services Act. See L01 to L06 in the backlog.

### A3. Three figures the process guides state with no matching fact

The process guides cite a source link per stage, which is good. But three stated figures appear in no fact file:

| Process | Stated | Found in facts? |
| --- | --- | --- |
| Wage claim, stage 3 | "Appeal to the High Court within 14 days of the order" | No |
| Homebuyer claim, stage 2 | "The developer has 14 days to file a defence" | No |
| Homebuyer claim | Tribunal limit RM25,000 vs RM50,000 | README says **unresolved**; the app uses RM50,000 from the ministry FAQ and tells the model not to say RM250,000 |

Each rests on a ministry FAQ page I could not open. Treat them as "to verify" until read from the Act or the Tribunal rules.

### A4. The office directory

`agencies.json`: 65 offices, all with a source and a date, which is good. But:

- **No Legal Aid (JBG) office**, though every "not covered" answer sends people to Legal Aid.
- **Opening hours are blank for all 65 offices.**
- No JTK office for Sabah, Putrajaya or Labuan; no JPPM office for Putrajaya or Labuan. (Penang is stored as `Penang`, so it is covered.)
- Only one KPDN, one PDPC and one TTPR entry for the whole country.

### A5. An inconsistency to resolve

`evals/cases.yaml` contains `nocover-syariah-ms`, which expects "not covered" for a Muslim divorce and custody question. The
fact base holds `islamic_family.md` with 16 facts. Either the case is out of date or the file is not meant to be used for that
question. The team should decide which.

## B. Laws to add: what is missing (26 topics)

Full detail for each is in [`KIRO_law_backlog.csv`](KIRO_law_backlog.csv) (what a person asks, the law, what the app has, where to
read it, what I confirmed, what to do first). Summary:

**P1: can hurt a person or give a wrong answer (11).**
Rape and sexual assault · stalking (s.507A and later) · theft, robbery, hurt, extortion · bail · Domestic Violence Act depth ·
Financial Services Act and BNM's unauthorised e-banking policy · **minimum wage** (Order 2024, RM1,700 from 1 Feb 2025) ·
**SOCSO injury and EIS job-loss benefits** · lay-off and retrenchment benefits · house-loan arrears and auction · cyber
harassment and the 2025 amendment to s.233.

**P2: common and important (11).**
Online-shopping regulations (2024) · unfair contract terms and consumer guarantees · debt collection, credit reports, bankruptcy ·
rent increases and notice (tenancy has only 4 facts) · late delivery of homes (Schedules G and H) · whistleblower protection ·
retirement age · foreign domestic workers · PTPTN and private colleges · doctors and private hospitals · peaceful assembly.

**P3: lower (4).** Pollution and open burning · animal welfare · pyramid schemes · telco contracts.

**Two corrections to my own early guesses, so you do not repeat them:**
- Online shopping is governed by **Regulations** under the Consumer Protection Act 1999 (the 2024 Regulations replaced the 2012 ones),
  not by an "Act 852" as I first wrote.
- Stalking is **already** an offence (s.507A, in force 31 May 2023). It is missing from the app, not missing from the law.

**Where the app is thinnest relative to need.** Counting verified facts against the team's own "not yet verified" items, per area:

| Area | Verified | Unverified | Unverified per verified |
| --- | ---: | ---: | ---: |
| renting | 15 | 10 | **0.67** |
| scam | 10 | 6 | **0.60** |
| privacy | 11 | 6 | 0.55 |
| family | 16 | 7 | 0.44 |
| land | 29 | 11 | 0.38 |
| police | 8 | 3 | 0.38 |
| consumer | 27 | 10 | 0.37 |
| housing | 20 | 7 | 0.35 |
| work | 60 | 8 | 0.13 |
| gig | 15 | 2 | 0.13 |
| harassment | 50 | 4 | 0.08 |

Work, gig and harassment are strong. Renting, scams and privacy are the weakest, and they are also the topics ordinary people
ask about most. `tenancy` (4 facts) and `domestic_violence` (4 facts) are the two thinnest core files.

## C. Unverified material, separated by how much it matters

The team's own files list **683 items not yet verified**, in 173 of 174 files. By type:

| Type | Items | Why it matters |
| --- | ---: | --- |
| Fees, fines, rates, limits | 167 | A wrong figure is worse than none. The files already say "never state a fee" in several places. |
| "Amended since the reprint?" | 163 | The freshness list. 152 files. |
| Regulations, rules, forms, schedules | 127 | The practical steps people need are often in these. |
| Other / mixed | 135 | |
| Related Acts and state law | 53 | Sabah and Sarawak differences sit here. |
| Agency practice and contacts | 38 | Hotlines, counters, opening hours. |

**Care most about (can mislead or harm):**
1. Anything with a penalty or fine drawn from a 2006 reprint (A1).
2. The 997 line: the app says 8am to 8pm and "not a police report", while news reports say it is now 24 hours and counts as a
   report. The README records the conflict. `docs/KIRO_feedback.md` section 4.4 already raised it. It is unresolved.
3. The drug-treatment law: `docs/KIRO_drugs_topic.md` found Act A1726 (in force 22 Aug 2025) replaced what the app uses.
4. The figures in A3.

**Care less about (improves, does not mislead):** contacts and hotlines, forms and counter addresses, Sabah and Sarawak
differences already marked "not yet verified", and file-by-file "was the Act amended" checks on minor Acts (railways, fisheries,
printing presses).

### What the checks found in the team's favour
- None of the 169 topic rules states a number, period or amount that no verified fact supports.
- The deadline text (`deadlines.TEXT`) matches the facts; its only unsupported item is the Act's year in a name.
- The homebuyer conflict is handled openly, and the model is told not to state the unconfirmed figure.
- Every office in the directory has a source link and a verified date.

## D. How to use this

1. **Verify before adding.** For each P1 row, read the official text. If the portal blocks you, use a browser. Add facts only with
   a source URL and a date, as the README requires. Do not copy from a blog.
2. **Run the gap cases** (`python evals/run.py --cases evals/cases_gaps.yaml`, about 49 Bedrock calls) before and after. Before,
   the answers should come back uncited. After a fact is added, give its case a `must_cite` and set `expect_citation` to true.
3. **Do the cheap safety step first**: a prompt rule that the model must not state a penalty drawn from a fact marked "in this
   reprint", and that a serious "not covered" answer must still name the emergency line and Legal Aid.
4. **Re-read the oldest files that feed an area**: `tenancy`, `domestic_violence`, `epf_socso`, `land_peninsular`, `housing`,
   `small_claims`.

## E. What I did not do, and what is still unknown

- I did not read one official Act. Every confirmation above is from search results and secondary sources.
- I did not run the 49 gap cases against a model.
- My coverage test (66 everyday questions matched against fact text; 21 had no matching fact on strict terms) uses keyword matching. It shows what is **absent**; it cannot
  prove that a present fact is right or applies. A few of my early matches were noise and I removed them.
- The age figures come from a pattern match on "reprint ... YEAR" in each file's header. Some files give no year (22 files), so the
  count of old files is a floor, not a ceiling.
- Whether the model, given a question on a missing topic, would answer sensibly from nothing, or refuse, is untested.

Content from web sources was rephrased for compliance with licensing restrictions.

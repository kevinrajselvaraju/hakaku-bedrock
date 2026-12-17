# HAK AKU: which laws the app does not hold, and what in it is old or unverified

Written 17 December 2026 by Kiro, from the repository at `main`.

## Read this first: what this report does and does not say

**This report contains no verified law.** It does not state any Act number, section number, amendment, penalty or legal figure that
is not already in your own fact files. I could not read any government text: `lom.agc.gov.my`, `bnm.gov.my`, `malaysia.gov.my`,
`jtksm.gov.my`, `perkeso.gov.my`, `agc.gov.my`, `parlimen.gov.my`, `kehakiman.gov.my` and `fmos.org.my` all returned HTTP 403 to my fetch
tool, and my shell has no internet. An earlier version of this report listed Act numbers and sections taken from search results and
my own memory. I removed all of them, because none was checked against government text.

What this report **does** claim is only what you can check yourself in the repo:

- how many facts the fact files hold on a topic (a count; the way to repeat it is in section E),
- what the files say about their own age and doubt (quoted from the files),
- what a person sees today when a topic has no fact (I ran the real code with a scripted model reply).

For the topics in the backlog, the "law to look for" column gives **a name only**. A person must find the exact Act, read the
official text, and write the number, section and source URL into `backend/facts/` before the app may use it. Until then the
rule in your README applies: it is "Not yet verified" and the app must not use it.

## A. Concern first

### A1. Most of the law base is old, and the files say so

All figures are counted from your files.

| Measure | Result |
| --- | --- |
| Fact files with a reprint year of 2010 or earlier in their header | **128 of 174** (1,460 of 1,976 facts, 74%) |
| Files with a reprint year of 2006 | 122 |
| Files with no reprint year found in the header | 22 (so the old-file count is a floor) |
| Files whose own "Not yet verified" list says the Act may have been amended since the reprint | **152 of 174** (157 items) |
| Facts that state a prison term or fine | 96, of which 85 say "in this reprint" |
| Facts that carry a doubt marker in their own text ("old", "not read", "in this reprint") | 210 |
| Source portal | 1,872 of 1,976 facts cite one site, `lom.agc.gov.my`; your README warns it can serve old reprints |

**An example from your own file.** `communications_multimedia.md` says in its header: "The reprint is old (2006) and the Act has
been amended since, so the wording and penalties may no longer be current." The file still states prison terms "in this reprint".
I cannot tell you the current penalty, because I could not read the current text.

**What to do now, without reading any law.** The prompt has no general rule about penalties. A rule that the model must not state a
prison term or fine taken from a fact that says "in this reprint" removes the risk of quoting an out-of-date penalty at a person.

### A2. Serious situations with no law in the app

For someone describing a rape, I ran the real answer path with a scripted "not covered" reply. The person gets:

- "The verified facts do not cover sexual assault under the Penal Code."
- A deadline card that reads "No filing deadline is stated in our verified facts for this issue. Act early and keep your evidence."
- **No 999, no 15999, and no police or hospital step anywhere in the answer.**

The code adds "999" only to domestic violence answers and "997" only to scam answers. Every other serious case depends on what the
model writes. No fact in your files mentions rape or sexual assault as an offence, stalking, bail for ordinary offences, or the
financial services law (counts in the backlog).

### A3. Three figures the process guides state with no matching fact

`backend/data/processes.json` cites a source link for every stage, which is good. But three things it states are in no fact file:

| Process | The guide says | In the facts? |
| --- | --- | --- |
| Wage claim, stage 3 | "Appeal to the High Court within 14 days of the order" | No |
| Homebuyer claim, stage 2 | "The developer has 14 days to file a defence" | No |
| Homebuyer claim | Tribunal limit: RM50,000 | `housing.md` says the official reprint shows RM25,000, the RM50,000 comes from the ministry FAQ and a 2007 reproduction, and it is **unresolved**; the app uses RM50,000 and tells the model not to mention RM250,000 |

I could not open the ministry pages these rest on. Treat the first two as "to verify" before the presentation.

### A4. The office directory

`backend/data/agencies.json` has 65 offices, each with a source link and a date, which is good. But:

- There is **no Legal Aid (JBG) office**, though every "not covered" answer sends people to Legal Aid.
- **The opening-hours field is empty for all 65 offices.**
- There is no JTK office for Sabah, Putrajaya or Labuan, and no JPPM office for Putrajaya or Labuan.

### A5. One inconsistency to resolve

`evals/human/scenarios.yaml` has `nocover-syariah-ms`, which expects "not covered" for a Muslim divorce and custody question.
`islamic_family.md` holds 16 facts. The team should decide whether the case is out of date or the file is not meant for that question.

## B. Topics the fact files do not hold (26)

The full list is in [`KIRO_law_backlog.csv`](KIRO_law_backlog.csv). For each topic it gives: what a person asks, how many verified facts mention
it today (counted), which files already name it in their own "not yet verified" list, and the law family to look for by name only.

- **P1, can hurt a person or give a wrong answer (11):** rape and sexual assault, stalking, theft/robbery/hurt/extortion, bail, domestic
  violence in depth, bank disputes and unauthorised transactions, minimum wage for adults, SOCSO injury benefits and employment insurance for job
  loss, lay-off and retrenchment benefits, house-loan arrears and auction, online harassment and intimate images.
- **P2, common and important (11):** online shopping, unfair contract terms and guarantees, debt collection and credit reports and bankruptcy,
  rent increases and notice, late delivery of a home, whistleblower protection, private-sector retirement age, foreign domestic workers, student loans
  and private colleges, complaints about doctors, peaceful assembly.
- **P3, lower (4):** pollution and open burning, animal welfare, pyramid schemes, telecom contracts.

Fourteen of the 26 topics have **zero** matching facts. The rest have only passing mentions, which the CSV lists so you can check each one.

**Where the app is thinnest.** Counting each area's verified facts against the team's own "not yet verified" items (both from your files):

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

Work, gig and harassment are strong. Renting, scams and privacy are the weakest and are among the topics people ask about most.
`tenancy` (4 facts) and `domestic_violence` (4 facts) are the two thinnest core files.

## C. Unverified material, by how much it matters

Your files list **683 items not yet verified**, across 173 of 174 files.

| Type | Items | Note |
| --- | ---: | --- |
| Fees, fines, rates, limits | 167 | A wrong figure is worse than none. Several files already say "never state a fee". |
| Whether the Act was amended since the reprint | 163 | The freshness list (152 files). |
| Regulations, rules, forms, schedules | 127 | The practical steps people need are often here. |
| Other / mixed | 135 | |
| Related Acts and state law | 53 | Sabah and Sarawak differences sit here. |
| Agency practice and contacts | 38 | Hotlines, counters, opening hours. |

**Care most about (can mislead or harm):**
1. Any penalty or fine taken from a 2006 reprint (A1).
2. The 997 line. `scams.md` records that news reports say it now runs 24 hours and counts as a police report, while the official pages the team read still say 8am to 8pm and say a report is still needed. It is unresolved in the file; the app tells people to do both.
3. The drug-treatment file. `docs/KIRO_drugs_topic.md` (my earlier note) says the Act it uses may have been replaced. That note rests on a news report and a third-party copy, so it is itself **unverified**; a person must read the official text.
4. The three figures in A3.

**Care less about (improves the app, does not mislead):** contacts and hotlines, counter addresses and forms, and file-by-file "was it amended" checks on minor Acts.

### What the checks found in the team's favour
- None of the 169 topic rules in the prompt states a number, period or amount that no verified fact supports.
- The figures in `deadlines.TEXT` match the facts; the only unsupported item is the year in an Act's name.
- The homebuyer conflict is handled openly, and the model is told not to state the unconfirmed figure.
- Every office in the directory has a source link and a verified date.

## D. How to use this for the presentation

1. **Say what you have.** The app answers from 1,976 facts, each with a source URL and a date. It says so when a topic is not covered. That is
   the honest claim. Do not describe the backlog topics as covered.
2. **Verify before adding.** For each P1 row, someone with a browser reads the official text. Add a fact only with the source URL, the
   date checked, and the exact wording, as your README requires. Never copy from a blog or from this report.
3. **Run the gap cases** (`python evals/run.py --cases evals/cases_gaps.yaml`, 49 Bedrock calls) before and after. Before, the answers should come
   back uncited. After a fact is added, give that case a `must_cite` and set `expect_citation` to true.
4. **Take the cheap safety step first:** a prompt rule that bars penalties from "in this reprint" facts, and forces a serious "not covered"
   answer to name 999 or 15999 and Legal Aid.
5. **Re-read the oldest files that feed an area:** `tenancy`, `domestic_violence`, `epf_socso`, `land_peninsular`, `housing`, `small_claims`.

## E. How to repeat my counts, and what they cannot show

- Counts of facts per topic: search `backend/facts/*.md` for the topic's words (the CSV shows which words I used and which fact IDs matched).
- Age: each file's header has "reprint ... YEAR". I read the latest year in the first 1,500 characters. 22 files give none.
- "Not yet verified": the section of that name in each file (683 items).
- A keyword search shows what is **absent**. It cannot show that a fact that is present is right, or that it applies.
- I did not run the 49 gap cases or any other case against a model. There are no AWS credentials here.
- Whether, given a question on a missing topic, the model answers sensibly from nothing, refuses, or invents something, is **untested**. That is
  the first thing to learn from running the gap cases.

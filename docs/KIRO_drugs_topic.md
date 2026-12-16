# Drugs and ordinary people: what HAK AKU covers and what it misses

Written 16 Dec 2026 on branch `KIRO`, against `main` at `9f4a77e`. Report only: no application code was changed.
This is general information from the repo's checked law files and the sources linked below. It is not legal advice.

The question asked: a person is affected by someone who uses drugs. What can they report, to whom, and does HAK AKU help?

## 1. Who takes the report
There is no "Ministry of Drugs". The bodies that matter:

- **Police (PDRM):** crimes, threats and danger. 999 if anyone is in danger now.
- **AADK, the National Anti-Drugs Agency (Agensi Antidadah Kebangsaan):** treatment and rehabilitation, not crime reports. It appears to be a Home Ministry agency (the Home Minister announces its figures, for example [this report](https://newswav.com/article/aadk-reports-141-minors-received-rehabilitation-treatment-in-2025-A2607_XdSf1U)). An official AADK page was not opened to confirm.
- **Social Welfare Department (JKM), Talian Kasih 15999:** abuse and neglect.

## 2. Framing for the project
The harm comes from what a person does, not from the fact that they use drugs. Most people with a dependency harm no one. The project should treat three groups: the person affected, the family, and the person using drugs (fair arrest procedure, access to treatment).

## 3. How an ordinary person can be affected, and the app's coverage

| What happened | Where it goes | HAK AKU verified law |
| --- | --- | --- |
| Hit, threatened or controlled by a partner or relative | Police report, or an emergency protection order from a social welfare officer (no police report needed, DV-4) | Yes: Domestic Violence Act entries |
| A child neglected or hurt | Tell a Social Welfare Officer; 999 if in danger | Yes: Child Act entries |
| Money or property taken by a relative; Ah Long chasing someone's debts | Police report | Partly: DV and moneylender entries |
| Threats, noise or nuisance from a neighbour | Police report (Minor Offences Act NBR-2, NBR-5; Penal Code s.268) | Yes, Peninsular Malaysia only |
| Theft, break-in, snatch theft or assault by a stranger | Police report; 999 if in danger | **No.** No verified entries found |
| Hurt by a drug-impaired driver | Police report within 24 hours of an accident; insurer | **No** for drug-driving. Traffic and insurance rules are covered |
| Unsafe workplace because someone is impaired | Employer's safety duty, DOSH | Partly: Occupational Safety and Health entries |
| A relative needs treatment and refuses | AADK, a clinic, or a relative's application for involuntary psychiatric admission (MHA-4) | **Outdated**, see section 4 |
| Retaliation after reporting | Police report | Yes, Peninsular Malaysia only |

Searches of `backend/facts/` returned no file for: theft, house-breaking, snatching, assault or causing hurt, drug-impaired driving, restraining orders, compensation for crime victims, or AADK.

## 4. The drug-treatment law in the app is out of date
`backend/facts/drug_dependants.md` is built from the 2006 reprint of the Drug Dependants (Treatment and Rehabilitation) Act 1983 (Act 283). Its own "Not yet verified" list says the Act may have been amended and that the Ministry responsible and AADK's role were not checked.

It has been amended. [Act A1726](https://www.aipalync.org/document/view/3532) changes the name to cover "drug or substance dependants and drug or substance misusers", and [news reports](https://newswav.com/article/2-145-sought-voluntary-treatment-under-amended-drug-act-A2608_noI2wR) say it took effect on 22 August 2025. The reports describe wider access to voluntary treatment and coverage of substances beyond drugs, such as glue and ketum. New regulations were also published (for example [PUA 264/2025](https://aadk.aidan.work/wp-content/uploads/Lampiran-L-PUA-264-2025.pdf)).

A [news report from Nov 2025](https://newswav.com/article/health-ministry-moves-to-decriminalise-drug-use-A2511_N8eHnN) says the Health Ministry was moving to decriminalise drug use. What was actually passed was not confirmed.

Effect: entries DDT-1 to DDT-11 (and DDA-3, DDA-4, which describe consuming a drug and the supervision that follows) can be wrong today. An answer on this topic could send a family to the wrong process.

## 5. Suggested next steps
1. Read Act A1726 and the 2025 regulations from the official portal, then replace `drug_dependants.md` and review `dangerous_drugs.md` (`DDA-4`, `DDA-13`) against the amended text. Move anything unchecked under "Not yet verified".
2. Decide whether to add entries for the harms people actually report (theft, house-breaking, assault, drug-impaired driving, victim compensation) from the Penal Code and Road Transport Act, read from the official text.
3. Add an AADK entry (role, how a family seeks voluntary treatment) with its source page, and the official AADK contact details.
4. Add test cases for this topic to `evals/cases.yaml`, including Malay, Chinese and Tamil.

Not verified here: the official AADK pages, the full text of Act A1726, and what, if anything, was passed on decriminalisation. The links above include news sites and a third-party copy of the Act; check the official source before changing any fact file.

Content from web sources was rephrased for compliance with licensing restrictions.

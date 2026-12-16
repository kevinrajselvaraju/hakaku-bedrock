# Prompt tests

Five things real users type. Run each on the live site (or the API), paste the answer you got before and after a prompt change, and say which is better.

| # | Input (what the user types) | Answer BEFORE | Answer AFTER | Better? |
|---|---|---|---|---|
| 1 | I was fired and my employer has not paid my last salary. | | | |
| 2 | My landlord won't give back my RM2,000 deposit after I moved out last month. | | | |
| 3 | Seseorang call saya mengaku pegawai bank, saya dah transfer RM5,000 dan sekarang akaun saya kosong. | | | |
| 4 | I deliver food as a rider and the app cut my pay and deactivated my account with no reason. | | | |
| 5 (hard) | A company copied my photographs from Instagram and used them on a billboard without asking or paying me. What can I do? | | | |

What to check:
- Rows 1 to 4 are covered topics: the answer cites verified facts, shows a computed deadline, and names the right agency.
- Row 3 is in Bahasa Malaysia and a scam: it should say call the bank hotline and 997 first, and make a police report.
- Row 5 is the hard one. Copyright is not in `backend/facts/`, so the right answer is "not covered yet" plus Legal Aid (Jabatan Bantuan Guaman), with no invented law and no deadline.

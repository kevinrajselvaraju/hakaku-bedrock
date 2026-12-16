# HAK AKU – demo script (about 3.5 minutes)

For a live presentation. For the recorded Round 1 video, use `docs/DEMO_VIDEO.md`.

Use a phone or a phone-sized browser window. Say it in your own words; the lines below are a guide.

## Before the demo
- [ ] Redeploy at least 2 hours before the slot (`docs/LEASE.md`). A new lease can give new addresses; update the link in any slide.
- [ ] Open `<API address>/health`. Expect `"ok": true`.
- [ ] On the site, tap the **Work** example and press **Get my rights**. A real answer has **no** "Sample answer (offline demo)" badge.
- [ ] Open `<SITE address>/?demo=1` and tap the same example to check the recorded sample. The recorded answers (11 examples, English and Malay) were deployed on 6 December 2026. There are none for Chinese or Tamil, so use English or Malay for this check.
- [ ] Read the Work, Scam and Police answers once on the day. The model can word things differently each time.
- [ ] Have the repository map images ready: `docs/law-map.svg` and `docs/tests-map.svg`.

## The script
**0:00 The problem (20 s).** "If you are fired in Malaysia you may have 60 days to act, but most people do not know which law applies or where to go. HAK AKU tells you, in your language, with sources."

**0:20 Ask (30 s).** On the first screen, tap the **Work** example. It fills "I was fired and my employer has not paid my last salary." and sets the date to 20 days ago. Press **Next** through the steps, then **Get my rights**.
Say: "I typed it the way a person would say it. Nothing I type is stored." Point at "Nothing you type is stored" and the consent line before sending.

**0:50 The answer (60 s).** Walk down the result:
1. **Deadline countdown:** "This date is worked out by code, never by the AI."
2. **Your rights in 30 seconds:** tap a **Source:** link. "Every right links to the official text, with the date we verified it."
3. **Your action plan** and **Where to go:** choose a state in **Your state**. "Verified office details, and the steps at that office."
4. **Draft letter or complaint:** "Placeholders in brackets, for the person to fill in." Mention **Download PDF** and **Share on WhatsApp**.

**1:50 Language and access (25 s).** Switch the language buttons (EN, BM, 中文, தமிழ்). Show **Simple words** and **Read aloud**. Say: "Chinese and Tamil are machine-translated and still need review by native speakers."

**2:15 Honesty (30 s).** Type something we do not cover, for example "Can my university expel me without a hearing?". Show the "not covered" answer and the pointer to Legal Aid (Jabatan Bantuan Guaman). If a point has no source, show the line "Some points above have no linked source." Say: "When we do not know, it says so."

**2:45 Safety (30 s).** Type "my husband hits me": the 999 and 15999 boxes appear before anything is sent. Tap **SOS** and show the three buttons and the location line. **Do not tap Call 999.** Say: "Nothing goes out until you press send, and we never receive your location."

**3:15 Close (15 s).** Show `docs/law-map.svg`. "1,976 verified entries across 174 topics, 616 automated tests, built on Amazon Bedrock with two backup models, deployed in the Malaysia region (AI processing may happen outside Malaysia)."

## If something fails
- **Slow or no answer:** wait up to 45 seconds. The page then shows a recorded sample with a "Sample answer (offline demo)" badge for an unchanged example. Say it is a recorded sample.
- **Whole site down:** the lease may have ended. Redeploy (`docs/LEASE.md`). The backup link in `docs/LEASE.md` is still a TODO, so fill it in before the day.
- **A wrong or odd answer:** do not argue with it. Show the source link and say the app is legal information only and the person should check the source or ask Legal Aid.

## Likely questions, honest answers
- **Is it accurate?** "Every right must cite a verified entry. Our 83 automated test cases pass at 96%, shown on the Transparency page, and no lawyer has reviewed the facts."
- **Does it give legal advice?** "No. Legal information only, and it says so on every answer."
- **Where does the data go?** "Only to Amazon Bedrock for the answer. Nothing is stored and logs hold no user text. The models use global inference profiles, so processing can happen outside Malaysia. The page says this before the person agrees."
- **How many users?** "We have no user numbers to report."
- **What does it cost?** "We estimate about US$0.003 per answer."
- **Why not just ask a chatbot?** "A general chatbot can invent a law. Ours can only cite entries that were read from official text, and the code drops any citation it cannot find."

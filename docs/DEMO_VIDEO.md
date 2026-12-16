# HAK AKU – demo video script (recorded on localhost, about 4½ minutes)

For the Round 1 submission: MP4, 720p or 1080p, at most 5 minutes and 200 MB, named `CA26_SparkSurge_UTHM_Demo.mp4`.

The video is recorded on your own computer, so it costs nothing. The answers it shows are real Amazon Bedrock answers that we recorded on 6 December 2026 (`frontend/demo/`). Say so in the video: the Share tab shows a "Sample answer (offline demo)" badge.

Use only the example buttons. A question you type yourself needs the deployed API and will show an error here.

## Before you record
- [ ] Start the site from the repository folder: `python -m http.server 8123 --directory frontend`
- [ ] Open a **new private (InPrivate or Incognito) window**, so the gavel intro plays once and no language is saved. Go to http://localhost:8123
- [ ] Make the window 1920 × 1080 (or 1280 × 720) at 100% zoom. Hide the bookmarks bar, close other tabs and turn on Do Not Disturb.
- [ ] Rehearse once. Then close the private window and open a new one, so the intro plays again for the real take.
- [ ] Recorder: Windows Snipping Tool (**Record**, choose the browser window) or Xbox Game Bar (Win + Alt + R). Both save MP4. Check that the file is under 200 MB.
- [ ] Have these open in other tabs, ready to switch to: http://localhost:8123/laws.html, http://localhost:8123/trust.html, http://localhost:8123/how.html

## The script
Say it in your own words; the lines below are a guide. Times are cumulative.

**0:00 The problem (25 s).** Let the 3-second gavel intro play on the home page.
"If you are fired in Malaysia, you may have only 60 days to act. Most people do not know which law protects them, which office to go to, or how little time they have. HAK AKU, which means 'my rights', tells you in your own language, with the official source for every point."

**0:25 What we built (15 s).** Point at the figures under the headline.
"It runs on Amazon Bedrock, using only legal facts we checked against official text: 1,976 facts across 174 topics and 204 Acts and official sources."

**0:40 Ask a question (45 s).** Scroll to **Or start from an example** and tap **Work**.
"I'll use the Work example: 'I was fired and my employer has not paid my last salary.' A person can type this in their own words, or speak it."
Point at the consent line, then tick it. "Before anything is sent, the person agrees, and we say clearly that the AI step may run outside Malaysia. Nothing they type is stored."
Press **Next**. "The example fills in the area and the date: work, 20 days ago." Press **Get my rights**.

**1:25 The answer (90 s).** Walk through the six tabs.
1. **Deadline:** "40 days left, last day shown. This date is calculated by our own code, never by the AI, so it can't be invented." Point at **Add to calendar**.
2. **Rights:** "Each right cites the Act and section, with the date we checked it." Point at a **Source** line.
3. **Plan:** "Clear steps: gather evidence, work out the amount, send a written demand, then go to the Labour Department."
4. **Where to go:** choose **Johor** (or your state) in **Your state**. "Verified office details for that state."
5. **Letter:** "A ready demand letter. The person fills in the brackets, and nothing they type here leaves the device." Point at **Download PDF**.
6. **Share:** "And a short summary they can send on WhatsApp." Point at the badge: "Because we're recording offline, this is a real answer from our Bedrock system that we saved, which is why it says 'Sample answer'."

**2:55 Four languages (40 s).** Scroll up, open the **EN** menu at the top and choose **BM**. Press **Mulakan kes baharu** (Start a new case), tap **Kerja**, tick the box, then press **Seterusnya** and **Dapatkan hak saya**.
"The whole app works in English, Bahasa Malaysia, Chinese and Tamil." Show the BM deadline card.
Then click **Undang-undang** (Laws we cover) in the top menu. "The language you choose stays the same on every page." Switch back to **EN** from the **BM** menu.
Say: "Chinese and Tamil are machine-translated and still need review by native speakers."

**3:35 Why you can trust it (40 s).**
- On **Laws we cover**: "Every topic in our law base, searchable, with the Acts and the date each was last checked."
- On **Transparency** (`trust.html`): "Our latest test run, what HAK AKU will and will not do, and how every fact is verified."
- On **How it works** (`how.html`): "The request goes from CloudFront and API Gateway to a Lambda function in the Malaysia region, which calls Amazon Bedrock: Claude Haiku 4.5, with Nova 2 Lite as a fallback, plus Guardrails. Citations are checked in code, and anything we haven't verified is left out."

**4:15 Close (20 s).** Back on the home page.
"HAK AKU gives legal information, not legal advice. When it doesn't know, it says so and points to Legal Aid (Jabatan Bantuan Guaman). No account, nothing stored. Know your rights, and act before the deadline."

Stop recording at about 4:35. Leave a few seconds of the home page at the end.

## After recording
- Watch it once: is every word on screen readable, and is the voice clear?
- Trim the start and end in the Clipchamp or Photos app if needed, then export MP4 at 1080p (or 720p).
- Rename it `CA26_SparkSurge_UTHM_Demo.mp4` and check: at most 5:00 and at most 200 MB.

## Things not to say
- Do not claim lawyer review, partnerships or user numbers: we have none.
- Do not say all processing stays in Malaysia: the models use global inference profiles.
- Do not say it is an official government service.

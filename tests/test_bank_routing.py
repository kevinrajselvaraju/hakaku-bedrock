"""Case bank: how a situation is read and routed before and after the model (intake, letters, summary, scrub).

Plain code only, no model. Each row is a different person, place, language or file. Where the code does something that
does not match what the person means, the row is listed in KNOWN_GAPS with the reason; the suite still passes, and it
fails the day a gap is fixed so the entry gets removed.
"""
import base64
import io
import os
import sys
import unittest
import zipfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
import deadlines  # noqa: E402
import intake  # noqa: E402
import letters  # noqa: E402
import scrub  # noqa: E402
import summary  # noqa: E402

TODAY = deadlines.dt.date(2026, 12, 6)

KNOWN_GAPS = {
    "dismissed:ms-active-buang": "'Majikan buang kerja saya' (the employer threw me out) is not seen as a dismissal; only the passive 'dibuang kerja' is",
    "letter:zh-fired": "a Chinese dismissal story gets the generic complaint letter: the letter chooser reads only English and Malay words",
    "letter:zh-wages": "a Chinese unpaid-wages story gets the generic complaint letter, same reason",
    "letter:ta-fired": "a Tamil dismissal story gets the generic complaint letter, same reason",
    "letter:ta-wages": "a Tamil unpaid-wages story gets the generic complaint letter, same reason",
    "letter:ms-ot": "'tidak bayar OT' (overtime not paid) is not recognised as unpaid wages",
}

# ---- is this a dismissal? (the 60-day clock depends on it) ----
DISMISSED_YES = [
    ("en-fired", "I was fired yesterday"), ("en-sacked", "They sacked me on Friday"),
    ("en-terminated-job", "My employer terminated my job without notice"), ("en-dismissed", "I got dismissed after I complained"),
    ("en-let-go", "The company let me go last week"), ("en-laid-off", "I was laid off when the branch closed"),
    ("en-let-me-go", "My manager said they will let me go on Monday"), ("en-terminated-boss", "My boss terminated me today"),
    ("en-dismissal-noun", "I want to challenge my dismissal"), ("ms-dipecat", "Saya dipecat semalam"),
    ("ms-diberhentikan", "Saya diberhentikan kerja minggu lepas"), ("ms-ditamatkan", "Kontrak saya ditamatkan tiba-tiba"),
    ("ms-dibuang-kerja", "Saya dibuang kerja tanpa sebab"), ("ms-dihentikan-kerja", "Saya dihentikan kerja oleh syarikat"),
    ("ms-active-buang", "Majikan buang kerja saya tanpa notis"), ("zh-jiegu", "老板昨天把我解雇了"),
    ("zh-kaichu", "我被开除了"), ("zh-cituì", "公司辞退了我"), ("zh-chao", "我被炒鱿鱼了"), ("ta-pani-neekkam", "எனக்கு பணிநீக்கம் செய்தார்கள்"),
    ("ta-neekkinaargal", "என்னை வேலையிலிருந்து நீக்கினார்கள்"), ("mixed-manglish", "boss kata I kena sacked lah"),
    ("upper-case", "I WAS FIRED TODAY"), ("terminated-with-work-word", "My job contract was terminated by the company"),
]
DISMISSED_NO = [
    ("not-let-go-bathroom", "My landlord would not let me go to the bathroom"), ("not-let-go-home", "He did not let me go home early"),
    ("cannot-let-go", "I can't let go of this anger"), ("netflix", "My Netflix subscription was terminated"),
    ("supplier-contract", "The contract with my supplier was terminated"), ("telco", "My phone plan was terminated by the telco"),
    ("tenancy-terminated", "My tenancy was terminated by the landlord"), ("gym", "The gym terminated my membership"),
    ("resigned", "I resigned last month"), ("quit", "I quit because of the pay"), ("promoted", "I was promoted last week"),
    ("ms-resign", "Saya letak jawatan sendiri"), ("ms-not-allowed", "Majikan tidak benarkan saya pergi"),
    ("zh-resign", "我自己辞职了"), ("ta-left", "நான் வேலையை விட்டு விலகினேன்"), ("empty", ""),
    ("rent-only", "My landlord keeps my deposit"), ("scam", "A caller took RM5,000 from my account"),
    ("never-let-go", "They never let me go on leave"), ("none-type", None),
]

# ---- which part of Malaysia? (unpaid wages and labour law differ by place) ----
REGIONS = [
    ("kuching", "I work in Kuching", "Sarawak"), ("kota-kinabalu", "Kerja di Kota Kinabalu", "Sabah"),
    ("sabah-zh", "我在沙巴工作", "Sabah"), ("sarawak-zh", "我在砂拉越工作", "Sarawak"), ("sarawak-ta", "நான் சரவாக்கில் வேலை", "Sarawak"),
    ("sabah-ta", "நான் சபாவில் வேலை செய்கிறேன்", "Sabah"), ("selangor", "I live in Selangor", "Peninsular"),
    ("johor", "Kerja di Johor Bahru", "Peninsular"), ("penang", "I work in Penang", "Peninsular"),
    ("pulau-pinang", "Saya kerja di Pulau Pinang", "Peninsular"), ("kl", "I work in Kuala Lumpur", "Peninsular"),
    ("perak", "Kilang saya di Perak", "Peninsular"), ("kelantan", "Majikan saya di Kelantan", "Peninsular"),
    ("terengganu", "Terengganu factory, 3 years", "Peninsular"), ("melaka", "Kedai di Melaka", "Peninsular"),
    ("negeri-sembilan", "Saya di Negeri Sembilan", "Peninsular"), ("putrajaya", "Work at a ministry in Putrajaya", "Peninsular"),
    ("peninsular-zh", "我在西马工作", "Peninsular"), ("semenanjung", "Kerja di Semenanjung", "Peninsular"),
    ("sandakan-sabah", "Kerja di Sandakan Sabah", "Sabah"), ("kuching-sarawak", "Kuching, Sarawak", "Sarawak"),
    ("upper-case", "I WORK IN SABAH", "Sabah"), ("label-wins", "I work in Sabah [Location: Sarawak]", "Sarawak"),
    ("label-peninsular", "[Location: Peninsular] shop assistant", "Peninsular"),
    ("two-regions-is-unclear", "I moved from Sabah to Selangor", ""), ("both-borneo", "Sabah and Sarawak both", ""),
    ("unlisted-town-ipoh", "I work in Ipoh", ""), ("unlisted-town-miri", "tinggal di Miri", ""),
    ("unlisted-labuan", "working in Labuan", ""), ("abbreviation-kl", "kerja kat KL", ""),
    ("no-place", "My boss did not pay me", ""), ("empty", "", ""), ("sabah-in-a-word", "Sabahan friends told me", ""),
]

# ---- which letter template? ----
LETTERS = [
    ("en-salary", "work", "my salary was not paid for 2 months", "unpaid_wages"), ("en-fired", "work", "I was fired", "dismissal_reasons"),
    ("ms-gaji", "work", "gaji tak dibayar", "unpaid_wages"), ("ms-upah", "work", "upah belum dibayar", "unpaid_wages"),
    ("both-prefers-wages", "unsure", "I was sacked and unpaid wages", "unpaid_wages"), ("ms-dipecat", "work", "saya dipecat semalam", "dismissal_reasons"),
    ("renting-deposit", "renting", "landlord keeps my deposit", "deposit_refund"), ("ms-deposit", "renting", "deposit tak dipulangkan", "deposit_refund"),
    ("unsure-deposit", "unsure", "deposit not returned", "deposit_refund"), ("lockout-no-deposit", "renting", "he locked me out", "complaint_cover"),
    ("consumer", "consumer", "phone broken after a week", "consumer_refund"), ("privacy", "privacy", "company leaked my data", "pdpa_access"),
    ("police", "police", "brother arrested", "legal_aid"), ("family", "family", "husband hits me", "legal_aid"), ("land", "land", "company on our land", "legal_aid"),
    ("scam", "scam", "bank scam", "complaint_cover"), ("gig", "gig", "grab banned me", "complaint_cover"),
    ("harassment", "harassment", "boss touches me", "complaint_cover"), ("housing", "housing", "developer late handing over", "complaint_cover"),
    ("work-deposit-word-ignored", "work", "the deposit for my uniform", "complaint_cover"),
    ("consumer-wages-word-ignored", "consumer", "unpaid by the shop for my refund", "consumer_refund"),
    ("unknown-area", "nonsense", "salary not paid", "complaint_cover"), ("none-area", None, "I was fired", "complaint_cover"),
    ("whole-word-only", "work", "the salaryman manual", "complaint_cover"), ("upper", "work", "SALARY NOT PAID", "unpaid_wages"),
    ("zh-fired", "work", "我被解雇了", "dismissal_reasons"), ("zh-wages", "work", "老板没发工资", "unpaid_wages"),
    ("ta-fired", "work", "எனக்கு பணிநீக்கம் செய்தார்கள்", "dismissal_reasons"), ("ta-wages", "work", "சம்பளம் கொடுக்கவில்லை", "unpaid_wages"),
    ("ms-ot", "work", "majikan tidak bayar OT", "unpaid_wages"),
]

# ---- which questions does the app ask first? (area, text, has exact date) ----
NEEDS = [
    ("work-fired-no-place-no-date", "work", "I was fired", False, ["location", "event_date"]),
    ("work-fired-place-no-date", "work", "I was fired in Sabah", False, ["event_date"]),
    ("work-fired-all-known", "work", "I was fired in Sabah", True, []),
    ("work-wages-no-place", "work", "salary not paid", False, ["location"]),
    ("work-wages-with-place", "work", "salary not paid in Johor", False, []),
    ("work-zh-fired", "work", "我被解雇了", False, ["location", "event_date"]),
    ("work-ms-fired", "work", "saya dipecat", False, ["location", "event_date"]),
    ("work-ta-fired", "work", "எனக்கு பணிநீக்கம் செய்தார்கள்", False, ["location", "event_date"]),
    ("consumer-no-amount", "consumer", "phone broke after a week", False, ["amount_rm"]),
    ("consumer-rm", "consumer", "phone broke cost RM500", False, []),
    ("consumer-rm-spaced", "consumer", "phone broke cost RM 500", False, []),
    ("consumer-bracket-amount", "consumer", "telefon rosak [Amount: 500]", False, []),
    ("consumer-zh-amount", "consumer", "手机坏了，花了马币 500", False, []),
    ("consumer-ta-amount", "consumer", "தொலைபேசி பழுது ரிங்கிட் 500", False, []),
    ("renting-never-asks", "renting", "landlord problem", False, []),
    ("police-never-asks", "police", "brother arrested", False, []),
    ("scam-never-asks", "scam", "bank scam", False, []),
    ("family-never-asks", "family", "husband hits me", False, []),
    ("unsure-never-asks", "unsure", "I was fired", False, []),
    ("work-place-from-label", "work", "fired [Location: Sarawak]", False, ["event_date"]),
    ("work-place-kuching", "work", "salary not paid, shop in Kuching", False, []),
    ("work-place-kota-kinabalu", "work", "salary not paid, shop in Kota Kinabalu", False, []),
    ("work-place-selangor", "work", "salary not paid, shop in Selangor", False, []),
    ("work-place-johor", "work", "salary not paid, shop in Johor", False, []),
    ("work-place-kuala-lumpur", "work", "salary not paid, shop in Kuala Lumpur", False, []),
    ("work-place-penang", "work", "salary not paid, shop in Penang", False, []),
    ("work-place-pulau-pinang", "work", "salary not paid, shop in Pulau Pinang", False, []),
    ("work-place-perak", "work", "salary not paid, shop in Perak", False, []),
    ("work-place-kedah", "work", "salary not paid, shop in Kedah", False, []),
    ("work-place-kelantan", "work", "salary not paid, shop in Kelantan", False, []),
    ("work-place-terengganu", "work", "salary not paid, shop in Terengganu", False, []),
    ("work-place-pahang", "work", "salary not paid, shop in Pahang", False, []),
    ("work-place-melaka", "work", "salary not paid, shop in Melaka", False, []),
    ("work-place-negeri-sembilan", "work", "salary not paid, shop in Negeri Sembilan", False, []),
    ("work-place-perlis", "work", "salary not paid, shop in Perlis", False, []),
    ("work-place-putrajaya", "work", "salary not paid, shop in Putrajaya", False, []),
    ("work-place-semenanjung", "work", "salary not paid, shop in Semenanjung", False, []),
    ("work-place-peninsular", "work", "salary not paid, shop in Peninsular", False, []),
    ("work-place-sabah", "work", "salary not paid, shop in Sabah", False, []),
    ("work-place-sarawak", "work", "salary not paid, shop in Sarawak", False, []),
    ("work-place-zh-sabah", "work", "我在沙巴的工厂工资没发", False, []),
    ("work-place-zh-sarawak", "work", "砂拉越的老板扣了我的工资", False, []),
    ("work-place-zh-peninsular", "work", "我在西马的店里被扣薪", False, []),
    ("work-place-ta-sabah", "work", "சபாவில் சம்பளம் தரவில்லை", False, []),
    ("work-place-ta-sarawak", "work", "சரவாக்கில் சம்பளம் தரவில்லை", False, []),
    ("work-place-ta-peninsular", "work", "தீபகற்பத்தில் சம்பளம் தரவில்லை", False, []),
    ("work-place-unlisted-town-still-asks", "work", "salary not paid, shop in Ipoh", False, ["location"]),
    ("work-place-not-a-whole-word", "work", "salary not paid, shop in Perakian Heights", False, ["location"]),
]

# ---- is this line about the same thing? (evidence checklist de-duplication) ----
SIMILAR = [
    ("same", "Copy of your payslips", "Payslips", True), ("reworded", "Your employment contract", "Employment contract copy", True),
    ("different", "Bank statements", "Termination letter", False), ("empty-left", "", "Payslips", False),
    ("empty-right", "Payslips", "", False), ("stop-words-only", "the of", "a an", False),
    ("ms-same", "Salinan slip gaji", "Slip gaji", True), ("ms-different", "Kontrak kerja", "Resit pembayaran", False),
]

CHECKLIST_ISSUES = ["unfair_dismissal", "wage_claim", "deposit", "consumer_claim", "arrest", "domestic_violence",
                    "gig_deactivation", "gig_dispute", "homebuyer_claim", "other"]


class TestDismissalDetector(unittest.TestCase):
    def test_a_dismissal_is_seen(self):
        for cid, text in DISMISSED_YES:
            with self.subTest(cid):
                got = intake.dismissed(text)
                if f"dismissed:{cid}" in KNOWN_GAPS:
                    self.assertFalse(got, f"dismissed:{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertTrue(got, text)

    def test_other_endings_are_not_a_dismissal(self):
        for cid, text in DISMISSED_NO:
            with self.subTest(cid):
                self.assertFalse(intake.dismissed(text), text)


class TestRegion(unittest.TestCase):
    def test_place_is_found_only_when_clear(self):
        for cid, text, expected in REGIONS:
            with self.subTest(cid):
                self.assertEqual(intake.region(text), expected, text)


class TestLetterChoice(unittest.TestCase):
    def test_template(self):
        for cid, area, text, expected in LETTERS:
            with self.subTest(cid):
                got = letters.pick(area, text)
                if f"letter:{cid}" in KNOWN_GAPS:
                    self.assertNotEqual(got, expected, f"letter:{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertEqual(got, expected, text)

    def test_every_template_exists_in_english_and_malay(self):
        names = {row[3] for row in LETTERS}
        for name in names:
            for lang in ("en", "ms"):
                with self.subTest(f"{name}/{lang}"):
                    self.assertTrue(letters.load(name, lang))

    def test_zh_and_ta_use_the_english_structure(self):
        for lang in ("zh", "ta", "fr", None):
            with self.subTest(repr(lang)):
                self.assertEqual(letters.load("unpaid_wages", lang), letters.load("unpaid_wages", "en"))

    def test_reply_date_is_seven_days_on(self):
        for cid, today, lang, expected in (
            ("en", TODAY, "en", "13 Dec 2026"), ("ms", TODAY, "ms", "13 Dis 2026"), ("zh", TODAY, "zh", "2026年12月13日"),
            ("year-end", deadlines.dt.date(2026, 12, 28), "en", "4 Jan 2027"), ("leap", deadlines.dt.date(2028, 2, 25), "en", "3 Mar 2028"),
        ):
            with self.subTest(cid):
                self.assertEqual(letters.finish("Reply by [REPLY BY].", today, lang), f"Reply by {expected}.")

    def test_round_bracket_gaps_become_placeholders(self):
        for cid, text, expected in (
            ("reply", "(reply within 7 days)", "[REPLY BY]"), ("period", "(period)", "[SALARY PERIOD]"),
            ("amount", "(amount in RM)", "[AMOUNT RM]"), ("amount-short", "(amount)", "[AMOUNT RM]"),
            ("job", "(job title)", "[JOB TITLE]"), ("ms-job", "(jawatan)", "[JOB TITLE]"),
            ("dismissal", "(date of dismissal)", "[DATE OF DISMISSAL]"), ("purchase", "(purchase date)", "[PURCHASE DATE]"),
            ("moveout", "(move-out date)", "[MOVE OUT DATE]"), ("ms-amount", "(jumlah)", "[AMOUNT RM]"),
        ):
            with self.subTest(cid):
                out = letters.finish(text, TODAY, "en")
                self.assertNotIn("(", out)
                if expected != "[REPLY BY]":
                    self.assertEqual(out, expected)

    def test_non_text_letter_is_empty(self):
        for value in (None, 5, ["x"], {"a": 1}):
            with self.subTest(repr(value)):
                self.assertEqual(letters.finish(value, TODAY, "en"), "")


class TestQuestions(unittest.TestCase):
    def test_which_questions_are_asked(self):
        for cid, area, text, has_date, expected in NEEDS:
            with self.subTest(cid):
                exact = TODAY if has_date else None
                self.assertEqual([q["key"] for q in intake.needs(area, text, exact, "en")], expected)

    def test_questions_exist_in_all_four_languages_with_place_choices(self):
        for lang in ("en", "ms", "zh", "ta"):
            with self.subTest(lang):
                qs = intake.needs("work", "I was fired", None, lang)
                self.assertEqual([q["key"] for q in qs], ["location", "event_date"])
                self.assertTrue(all(q["question"].strip() for q in qs))
                self.assertEqual([o["value"] for o in qs[0]["options"]], ["Peninsular", "Sabah", "Sarawak"])
                self.assertTrue(all(o["label"].strip() for o in qs[0]["options"]))
                self.assertEqual(qs[1]["options"], [])


class TestEvidenceList(unittest.TestCase):
    def test_similar(self):
        for cid, a, b, expected in SIMILAR:
            with self.subTest(cid):
                self.assertEqual(intake.similar(a, b, "ms" if cid.startswith("ms") else "en"), expected)

    def test_chinese_is_compared_by_characters(self):
        self.assertTrue(intake.similar("工资单复印件", "工资单", "zh"))
        self.assertFalse(intake.similar("银行对账单", "解雇信", "zh"))

    def test_repeats_are_dropped_and_the_list_is_capped(self):
        out = intake.evidence(["Payslips", "Employment contract"], ["Copy of payslips", "Termination letter", "", None, "Contract of employment copy"])
        self.assertEqual(out[:2], ["Payslips", "Employment contract"])
        self.assertIn("Termination letter", out)
        self.assertNotIn("Copy of payslips", out)
        words = ["passport", "receipt", "invoice", "photograph", "recording", "screenshot", "affidavit", "diary", "voucher", "ticket",
                 "warranty", "brochure", "licence", "permit", "certificate", "statement", "timetable", "roster", "agreement", "quotation"]
        self.assertEqual(len(intake.evidence([], words)), 14)

    def test_every_issue_has_a_checklist_in_all_languages(self):
        for issue in CHECKLIST_ISSUES + ["not_a_real_issue"]:
            for lang in ("en", "ms", "zh", "ta"):
                with self.subTest(f"{issue}/{lang}"):
                    items = intake.checklist(issue, lang)
                    self.assertTrue(items)
                    self.assertTrue(all(isinstance(x, str) and x.strip() for x in items))

    def test_checklists_have_the_same_length_in_every_language(self):
        for issue in CHECKLIST_ISSUES:
            with self.subTest(issue):
                self.assertEqual(len({len(intake.checklist(issue, lang)) for lang in ("en", "ms", "zh", "ta")}), 1)


# ---- the model's own text on its way out ----
ALLOWED = ("Legal Aid line 03-2687 2300. Visit https://www.jbg.gov.my/ or https://www.mohr.gov.my/index. "
           "Talian Kasih 15999. Scam hotline 997. Emergency 999. See Act 265 section 20.")
SCRUB_CASES = [
    # (id, model text, expected after cleaning)
    ("known-phone", "Call 03-2687 2300 now", "Call 03-2687 2300 now"),
    ("known-phone-spaced", "Call 03 2687 2300", "Call 03 2687 2300"),
    ("unknown-mobile", "Call 012-345 6789", "Call ______"),
    ("unknown-mobile-60", "whatsapp +6012 345 6789", "whatsapp ______"),
    ("unknown-landline-ms", "hubungi 03-9999 8888", "hubungi ______"),
    ("foreign-number", "Ring +44 20 7946 0958 for a refund", "Ring ______ for a refund"),
    ("toll-free", "Contact 1-800-88-1234", "Contact ______"),
    ("known-short-call", "Call 15999 for help", "Call 15999 for help"),
    ("known-997", "dial 997 today", "dial 997 today"),
    ("always-999", "Call 999", "Call 999"),
    ("zh-known-short", "致电 15999", "致电 15999"),
    ("zh-known-phone", "拨打 03-2687 2300", "拨打 03-2687 2300"),
    ("invented-short", "Call 1999 now", "Call ______ now"),
    ("invented-short-4", "Call 8000", "Call ______"),
    ("invented-short-5", "Call 12345", "Call ______"),
    ("short-number-without-call-word", "Case 8000 was opened", "Case 8000 was opened"),
    ("known-link", "See https://www.jbg.gov.my/", "See https://www.jbg.gov.my/"),
    ("known-host-only", "See www.jbg.gov.my", "See www.jbg.gov.my"),
    ("known-deep-link", "Go to https://www.mohr.gov.my/index", "Go to https://www.mohr.gov.my/index"),
    ("invented-link", "Visit www.scam-shop.com", "Visit ______"),
    ("invented-https", "Pay at https://pay-now.xyz/refund", "Pay at ______"),
    ("short-link", "go to bit.ly/abc123", "go to ______"),
    ("bare-domain", "check refund-help.com today", "check ______ today"),
    ("part-of-known-is-not-known", "Visit https://www.jbg.gov.my/secret-form", "Visit ______"),
    ("trailing-dot-kept", "Visit www.fake-site.net.", "Visit ______."),
    ("html-tag-removed", "Keep copies </whatsapp> of letters", "Keep copies  of letters"),
    ("bold-tag-removed", "<b>Act now</b>", "Act now"),
    ("placeholder-kept", "Dear [OTHER PARTY], I am owed [AMOUNT RM]", "Dear [OTHER PARTY], I am owed [AMOUNT RM]"),
    ("section-number-kept", "See section 20 of Act 265", "See section 20 of Act 265"),
    ("plain-text", "Keep your payslips and write to your employer", "Keep your payslips and write to your employer"),
    ("year-is-not-a-phone", "In 2024 the rule changed", "In 2024 the rule changed"),
    ("money-is-not-a-phone", "You are owed RM1,250,000.50", "You are owed RM1,250,000.50"),
    ("ic-like-date", "Filed 2026-11-30 at the office", "Filed 2026-11-30 at the office"),
    ("two-bad-in-one", "Call 012-345 6789 or visit www.fake-aid.org", "Call ______ or visit ______"),
    ("tamil-with-invented-phone", "அழைக்கவும் 013-444 5566 உடனே", "அழைக்கவும் ______ உடனே"),
    ("malay-with-invented-link", "Layari www.tuntut-wang.com sekarang", "Layari ______ sekarang"),
]


class TestOutputFilter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scrub = scrub.Scrubber(ALLOWED)

    def test_text(self):
        for cid, text, expected in SCRUB_CASES:
            with self.subTest(cid):
                self.assertEqual(self.scrub(text), expected)

    def test_it_reaches_inside_lists_and_dicts_and_leaves_other_types(self):
        got = self.scrub({"a": ["Call 012-345 6789", {"b": "www.fake.com"}], "n": 5, "t": True, "x": None, "s": "ok"})
        self.assertEqual(got, {"a": ["Call ______", {"b": "______"}], "n": 5, "t": True, "x": None, "s": "ok"})

    def test_nothing_is_allowed_when_nothing_is_verified(self):
        empty = scrub.Scrubber("")
        for cid, text, expected in (("link", "see https://www.jbg.gov.my/", "see ______"), ("phone", "03-2687 2300", "______"),
                                    ("short", "Call 15999", "Call ______"), ("emergency-stays", "Call 999", "Call 999")):
            with self.subTest(cid):
                self.assertEqual(empty(text), expected)

    def test_hostile_length_stays_fast(self):
        import time
        t0 = time.time()
        for piece in ("a.", "1 ", "+6 ", "www.", "http://", "<b ", "Call "):
            self.scrub((piece * 20000)[:20000])
        self.assertLess(time.time() - t0, 10)


# ---- is the WhatsApp summary in the right language? ----
SUMMARY = [
    ("en-ok", "Check the 60 days limit and keep your payslips for the claim.", "en", False),
    ("en-in-ms", "Semak had 60 hari dan simpan slip gaji untuk tuntutan anda.", "en", True),
    ("ms-ok", "Semak had 60 hari dan simpan slip gaji untuk tuntutan anda.", "ms", False),
    ("ms-in-en", "Check the 60 days limit and keep your payslips for the claim.", "ms", True),
    ("zh-never-checked", "检查60天期限", "zh", False), ("ta-never-checked", "60 நாள் வரம்பைச் சரிபார்க்கவும்", "ta", False),
    ("empty", "", "en", False), ("one-word", "hello", "en", False), ("short-malay-in-en", "Anda mesti hubungi majikan", "en", True),
    ("two-malay-words-only", "gaji dan", "en", False), ("three-malay-words", "gaji dan tuntutan", "en", True), ("names-and-numbers", "RM1,200 03-2687 2300", "ms", False),
    ("mixed-more-english", "Hubungi your employer and keep the payslips and claim for all days", "ms", True),
    ("mixed-more-malay", "Contact majikan dan simpan semua slip gaji untuk tuntutan", "en", True),
    ("unknown-language", "Semak had 60 hari", "fr", False),
]


class TestSummaryLanguage(unittest.TestCase):
    def test_wrong_language_is_noticed(self):
        for cid, text, lang, expected in SUMMARY:
            with self.subTest(cid):
                self.assertEqual(summary.wrong_language(text, lang), expected)

    def test_rebuild_is_in_the_right_language_and_fits(self):
        plan = [{"step": "Write to your employer."}, {"step": "Keep payslips"}, {"step": "Go to JTK"}, {"step": "Fourth step is dropped"}]
        en = summary.rebuild("en", "60 days left. Last day: 4 Feb 2027.", plan, "Labour Department (JTK).")
        self.assertTrue(en.startswith("HAK AKU: Deadline: 60 days left."))
        self.assertIn("1) Write to your employer; 2) Keep payslips; 3) Go to JTK.", en)
        self.assertNotIn("Fourth", en)
        self.assertTrue(en.endswith("Where to go: Labour Department (JTK)."))
        ms = summary.rebuild("ms", "Hari ini hari terakhir.", plan[:1], "JTK")
        self.assertTrue(ms.startswith("HAK AKU: Tarikh akhir:") and "Langkah seterusnya:" in ms and "Ke mana: JTK." in ms)
        self.assertEqual(summary.rebuild("zh", "x", [], ""), "HAK AKU: Deadline: x")  # languages without labels use English
        self.assertEqual(len(summary.rebuild("en", "x" * 2000, plan, "y" * 500)), 700)
        self.assertFalse(summary.wrong_language(summary.rebuild("en", "5 days left.", plan, "JTK"), "en"))


# ---- Word and photo files ----
def docx(body_xml):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document><w:body>{body_xml}</w:body></w:document>")
    return out.getvalue()


def para(text, attrs=""):
    return f"<w:p><w:r><w:t{attrs}>{text}</w:t></w:r></w:p>"


DOCX_CASES = [
    ("one-paragraph", docx(para("Termination letter")), "Termination letter"),
    ("two-paragraphs", docx(para("Dear Mr Tan") + para("You are dismissed")), "Dear Mr Tan\nYou are dismissed"),
    ("preserve-space", docx(para(" spaced words ", ' xml:space="preserve"')), "spaced words"),
    ("tab-between", docx("<w:p><w:r><w:t>Name</w:t><w:tab/><w:t>Lim</w:t></w:r></w:p>"), "Name Lim"),
    ("line-break", docx("<w:p><w:r><w:t>Line one</w:t><w:br/><w:t>Line two</w:t></w:r></w:p>"), "Line one\nLine two"),
    ("entities-decoded", docx(para("Pay &amp; benefits &lt;10 days&gt;")), "Pay & benefits <10 days>"),
    ("quote-entities", docx(para("&quot;final&quot; notice &#39;today&#39;")), "\"final\" notice 'today'"),
    ("chinese", docx(para("公司通知您被解雇")), "公司通知您被解雇"),
    ("tamil", docx(para("உங்கள் வேலை முடிவுக்கு வந்தது")), "உங்கள் வேலை முடிவுக்கு வந்தது"),
    ("malay", docx(para("Notis penamatan perkhidmatan")), "Notis penamatan perkhidmatan"),
    ("blank-lines-collapse", docx(para("A") + "<w:p></w:p><w:p></w:p>" + para("B")), "A\nB"),
    ("table-cells", docx("<w:tbl><w:tr><w:tc>" + para("Basic") + "</w:tc><w:tc>" + para("RM1,800") + "</w:tc></w:tr></w:tbl>"), "Basic\nRM1,800"),
    ("empty-document", docx(""), ""),
    ("no-text-nodes", docx("<w:p><w:r></w:r></w:p>"), ""),
]


class TestWordFiles(unittest.TestCase):
    def test_text_comes_out(self):
        for cid, raw, expected in DOCX_CASES:
            with self.subTest(cid):
                self.assertEqual(intake.docx_text(raw), expected)

    def test_unreadable_files_give_empty_text(self):
        bad = io.BytesIO()
        with zipfile.ZipFile(bad, "w") as z:
            z.writestr("word/other.xml", "<x/>")
        huge = io.BytesIO()
        with zipfile.ZipFile(huge, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", "<w:t>" + "a" * (intake.MAX_DOCX_XML + 10) + "</w:t>")
        for cid, raw in (("not-a-zip", b"just some words"), ("empty-bytes", b""), ("zip-without-document", bad.getvalue()),
                         ("truncated-zip", docx(para("x"))[:40]), ("unpacks-too-large", huge.getvalue()),
                         ("invalid-utf8", self._invalid_utf8())):
            with self.subTest(cid):
                self.assertEqual(intake.docx_text(raw), "")

    @staticmethod
    def _invalid_utf8():
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("word/document.xml", b"<w:t>\xff\xfe\xfd</w:t>")
        return out.getvalue()

    def test_an_entity_bomb_has_nothing_to_expand(self):
        bomb = ('<?xml version="1.0"?><!DOCTYPE d [<!ENTITY a "aaaaaaaaaa"><!ENTITY b "&a;&a;&a;&a;&a;&a;&a;&a;&a;&a;">]>'
                "<w:document><w:body><w:p><w:r><w:t>&b;&b;&b;</w:t></w:r></w:p></w:body></w:document>")
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w") as z:
            z.writestr("word/document.xml", bomb)
        self.assertLess(len(intake.docx_text(out.getvalue())), 100)


def b64(raw):
    return base64.b64encode(raw).decode()


JPEG = b"\xff\xd8\xff\xe0" + b"0" * 64
PDF = b"%PDF-1.7\n" + b"0" * 64
CONTENT = [
    ("jpeg-ok", {"media_type": "image/jpeg", "data": b64(JPEG)}, "image"),
    ("pdf-ok", {"media_type": "application/pdf", "data": b64(PDF)}, "document"),
    ("docx-ok", {"media_type": intake.DOCX, "data": b64(docx(para("Hello")))}, "text"),
    ("jpeg-with-pdf-bytes", {"media_type": "image/jpeg", "data": b64(PDF)}, None),
    ("pdf-with-jpeg-bytes", {"media_type": "application/pdf", "data": b64(JPEG)}, None),
    ("png-not-allowed", {"media_type": "image/png", "data": b64(b"\x89PNG" + b"0" * 20)}, None),
    ("gif-not-allowed", {"media_type": "image/gif", "data": b64(b"GIF89a" + b"0" * 20)}, None),
    ("webp-not-allowed", {"media_type": "image/webp", "data": b64(b"RIFF" + b"0" * 20)}, None),
    ("html-not-allowed", {"media_type": "text/html", "data": b64(b"<html>")}, None),
    ("bad-base64", {"media_type": "image/jpeg", "data": "!!not base64!!"}, None),
    ("empty-data", {"media_type": "image/jpeg", "data": ""}, None),
    ("data-missing", {"media_type": "image/jpeg"}, None),
    ("data-not-string", {"media_type": "image/jpeg", "data": 12345}, None),
    ("no-media-type", {"data": b64(JPEG)}, None),
    ("not-a-dict", "image/jpeg", None), ("none", None, None), ("list", [{"media_type": "image/jpeg"}], None),
    ("jpeg-too-big", {"media_type": "image/jpeg", "data": b64(JPEG + b"0" * 3_700_000)}, None),
    ("pdf-too-big", {"media_type": "application/pdf", "data": b64(PDF + b"0" * (2 * 1024 * 1024))}, None),
    ("docx-with-no-words", {"media_type": intake.DOCX, "data": b64(docx(""))}, None),
    ("docx-not-a-zip", {"media_type": intake.DOCX, "data": b64(b"PK but not really")}, None),
]


class TestAttachments(unittest.TestCase):
    def test_only_real_files_of_three_kinds_get_through(self):
        for cid, attachment, kind in CONTENT:
            with self.subTest(cid):
                block = intake.content_block(attachment)
                if kind is None:
                    self.assertIsNone(block)
                else:
                    self.assertEqual(list(block), [kind])

    def test_a_word_file_is_sent_as_text_and_a_pdf_gets_a_neutral_name(self):
        self.assertEqual(intake.content_block({"media_type": intake.DOCX, "data": b64(docx(para("Hello there")))}), {"text": "Hello there"})
        self.assertEqual(intake.content_block({"media_type": "application/pdf", "data": b64(PDF)})["document"]["name"], "attachment")


# ---- the fields read from a document ----
FIELDS = [
    ("good-all", {"event_date": "2026-11-20", "notice_end_date": "2026-12-20", "amount_rm": 1850.5, "other_party_type": "employer",
                  "document_type": "dismissal_letter"}, ("2026-11-20", "2026-12-20", 1850.5, "employer", "dismissal_letter")),
    ("future-event-refused", {"event_date": "2027-01-01"}, ("", "", None, "other", "other")),
    ("old-event-refused", {"event_date": "2010-01-01"}, ("", "", None, "other", "other")),
    ("junk-dates", {"event_date": "yesterday", "notice_end_date": "tbc"}, ("", "", None, "other", "other")),
    ("notice-in-future-ok", {"notice_end_date": "2027-03-01"}, ("", "2027-03-01", None, "other", "other")),
    ("amount-zero", {"amount_rm": 0}, ("", "", None, "other", "other")),
    ("amount-negative", {"amount_rm": -50}, ("", "", None, "other", "other")),
    ("amount-string", {"amount_rm": "1800"}, ("", "", None, "other", "other")),
    ("amount-true", {"amount_rm": True}, ("", "", None, "other", "other")),
    ("amount-too-big", {"amount_rm": 2e9}, ("", "", None, "other", "other")),
    ("amount-rounds", {"amount_rm": 99.999}, ("", "", 100.0, "other", "other")),
    ("amount-tiny", {"amount_rm": 0.004}, ("", "", 0.0, "other", "other")),
    ("amount-int", {"amount_rm": 800}, ("", "", 800, "other", "other")),
    ("party-landlord", {"other_party_type": "landlord", "document_type": "tenancy_agreement"}, ("", "", None, "landlord", "tenancy_agreement")),
    ("party-unknown", {"other_party_type": "my cousin", "document_type": "love letter"}, ("", "", None, "other", "other")),
    ("not-a-dict", "event_date=2026-11-20", ("", "", None, "other", "other")),
    ("none", None, ("", "", None, "other", "other")),
    ("list", [1, 2], ("", "", None, "other", "other")),
    ("party-wrong-type", {"other_party_type": ["employer"]}, ("", "", None, "other", "other")),
]


class TestDocumentFields(unittest.TestCase):
    def test_fields_are_checked_not_trusted(self):
        for cid, raw, (event, notice, amount, party, doc) in FIELDS:
            with self.subTest(cid):
                got = intake.clean_fields(raw, TODAY)
                self.assertEqual((got["event_date"], got["notice_end_date"], got["amount_rm"], got["other_party_type"], got["document_type"]),
                                 (event, notice, amount, party, doc))

    def test_only_the_five_known_fields_come_out(self):
        got = intake.clean_fields({"event_date": "2026-11-20", "situation": "free text", "name": "A B"}, TODAY)
        self.assertEqual(set(got), {"event_date", "notice_end_date", "amount_rm", "other_party_type", "document_type"})


if __name__ == "__main__":
    unittest.main()

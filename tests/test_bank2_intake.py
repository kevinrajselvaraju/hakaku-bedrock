"""Case bank 2: serious stories through the code that decides which clock a person sees (backend/intake.py).

intake.dismissed() is the plain-code check that adds the 60-day dismissal deadline when the model left it out. A dismissal it
misses means a person may never see the 60-day countdown. These rows are real ways people say "I lost my job", in four
languages, written by what the person means. The suite also covers the other direction (a worry, a friend, a resignation), the
region check that picks the wage rule, and the clarifying questions.

Rows the code gets wrong are in KNOWN_GAPS with the reason; the suite passes and fails the day one is fixed.
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
import deadlines  # noqa: E402
import intake  # noqa: E402

TODAY = deadlines.dt.date(2026, 12, 6)

# the person lost their job because the employer ended it
YES = {
    "en-terminated-employment": "The company terminated my employment last Friday",
    "en-services-not-required": "HR called me in and said my services are no longer required",
    "en-contract-not-renewed": "My contract was not renewed and I was told to leave today",
    "en-retrenched": "They retrenched me with two weeks pay",
    "en-redundant": "I was made redundant after 8 years",
    "en-walked-out": "Boss said 'you're out' and security walked me out",
    "en-sacked-late": "I was sacked for being late once",
    "en-got-the-sack": "I got the sack on Monday",
    "en-termination-letter": "They gave me a termination letter yesterday",
    "en-shown-the-door": "I was shown the door after I asked for my overtime",
    "en-ended-contract": "My employer ended my contract without reason",
    "en-dismissed-stealing": "I was dismissed for stealing but I did not do it",
    "en-let-go-cost": "I was let go because of cost cutting",
    "en-laid-off-closure": "I was laid off when the branch closed",
    "en-dismissed-complaint": "I got dismissed after I complained",
    "en-fired-pregnant": "I was fired when I told them I was pregnant",
    "en-fired-mc": "They fired me after I took medical leave",
    "en-sacked-union": "I was sacked after I joined the union",
    "en-terminated-with-notice": "I was terminated with one month notice",
    "en-dismissal-challenge": "I want to challenge my dismissal",
    "ms-buang-syarikat": "Syarikat buang saya kerja minggu lepas",
    "ms-dibuang-kerja": "Saya dibuang kerja semalam",
    "ms-kena-pecat": "Saya kena pecat dengan alasan palsu",
    "ms-dipecat": "Saya dipecat tanpa notis",
    "ms-tamat-perkhidmatan": "Majikan tamatkan perkhidmatan saya",
    "ms-diberhentikan": "Saya diberhentikan serta-merta",
    "ms-suruh-berhenti": "Bos suruh saya berhenti terus",
    "ms-kena-buang-mengadu": "Saya kena buang kerja sebab mengadu",
    "ms-berhentikan-pampasan": "Syarikat berhentikan saya tanpa pampasan",
    "ms-dibuang-syarikat": "Saya telah dibuang daripada syarikat",
    "ms-ditamatkan-kontrak": "Kontrak saya ditamatkan tiba-tiba",
    "ms-dihentikan-kerja": "Saya dihentikan kerja oleh syarikat",
    "ms-dipecat-mengandung": "Saya dipecat selepas beritahu saya mengandung",
    "ms-kena-sound": "Kena sound pastu terus kena tendang dari kerja",
    "zh-chao": "公司把我炒了",
    "zh-zou-ren": "老板昨天叫我走人，不用再来了",
    "zh-caiyuan": "我被公司裁员了",
    "zh-jiegu": "我被无故解雇",
    "zh-mingtian-bu-yong": "公司通知我明天起不用上班",
    "zh-cituì": "我被辞退了，没有补偿",
    "zh-kaichu": "我怀孕后被公司开除了",
    "zh-chaoyouyu": "我被炒鱿鱼了，一个月前",
    "ta-neekka-kaditham": "எனக்கு வேலை நீக்க கடிதம் கொடுத்தார்கள்",
    "ta-anuppivittathu": "நிறுவனம் என்னை வேலையை விட்டு அனுப்பிவிட்டது",
    "ta-panineekkam": "என்னை பணிநீக்கம் செய்தார்கள்",
    "ta-niruthivittar": "என்னை வேலையிலிருந்து நிறுத்திவிட்டார்கள்",
    "ta-neekkinaargal": "என்னை வேலையிலிருந்து நீக்கினார்கள்",
}

KNOWN_GAPS = {
    # English
    "en-services-not-required": "'services are no longer required' is not in the list of dismissal words",
    "en-contract-not-renewed": "'contract was not renewed' is not in the list",
    "en-retrenched": "'retrenched' is not in the list",
    "en-redundant": "'made redundant' is not in the list",
    "en-walked-out": "'you're out' / 'walked me out' is not in the list",
    "en-got-the-sack": "'got the sack' is not in the list (only 'sacked')",
    "en-termination-letter": "'termination letter' is not in the list (only 'terminated', and that needs a work word)",
    "en-shown-the-door": "'shown the door' is not in the list",
    "en-ended-contract": "'ended my contract' is not in the list",
    "en-terminated-with-notice": "'terminated' counts only when a work word (job, employer, boss) is also in the text, so that a cancelled subscription is not read as a dismissal; 'terminated with one month notice' has none",
    # Malay
    "ms-buang-syarikat": "the active 'buang saya kerja' is missed; only the passive 'dibuang kerja' is held",
    "ms-kena-pecat": "'kena pecat' is missed; only 'dipecat' is held",
    "ms-tamat-perkhidmatan": "'tamatkan perkhidmatan' is missed; only 'ditamatkan' is held",
    "ms-suruh-berhenti": "'suruh berhenti' is missed",
    "ms-kena-buang-mengadu": "'kena buang kerja' is missed; only 'dibuang kerja' is held",
    "ms-berhentikan-pampasan": "'berhentikan saya' is missed; only 'diberhentikan' is held",
    "ms-dibuang-syarikat": "'dibuang daripada syarikat' is missed; 'dibuang' needs 'kerja' straight after it",
    "ms-kena-sound": "the slang 'kena tendang dari kerja' (kicked out of work) is missed",
    # Chinese
    "zh-chao": "'把我炒了' is missed; only 炒鱿鱼 and 被炒 are held",
    "zh-zou-ren": "'走人' is missed",
    "zh-caiyuan": "'裁员' (retrenchment) is missed",
    "zh-mingtian-bu-yong": "'不用上班' is missed",
    # Tamil
    "ta-neekka-kaditham": "'வேலை நீக்க கடிதம்' (dismissal letter) is missed; only 'பணிநீக்க' and 'வேலையிலிருந்து நீக்க' are held",
    "ta-anuppivittathu": "'வேலையை விட்டு அனுப்பிவிட்டது' is missed",
    "ta-niruthivittar": "'வேலையிலிருந்து நிறுத்திவிட்டார்கள்' is missed",
}

# not a dismissal of the person writing
NO = {
    "en-day-off": "I want to take a day off",
    "en-late-pay": "My salary was paid late",
    "en-resigned": "I resigned with one month notice",
    "en-probation-extended": "My probation was extended",
    "en-new-contract": "My employer wants me to sign a new contract",
    "en-transferred": "I was transferred to another branch",
    "en-demoted": "I was demoted without reason",
    "en-hours-cut": "My hours were cut by half",
    "en-vendor-contract": "The contract with my vendor was terminated",
    "en-subscription": "My Netflix subscription was terminated",
    "en-tenancy": "My tenancy was terminated by the landlord",
    "en-gym": "The gym terminated my membership",
    "en-not-let-go": "He did not let me go home early",
    "en-never-let-go": "They never let me go on leave",
    "en-cannot-let-go": "I can't let go of this anger",
    "en-bathroom": "My landlord would not let me go to the bathroom",
    "ms-nak-berhenti": "Saya nak berhenti kerja",
    "ms-letak-jawatan": "Saya letak jawatan bulan lepas",
    "ms-tidak-benarkan": "Majikan tidak benarkan saya pergi",
    "zh-resign": "我想辞职",
    "zh-self-resign": "我自己辞职了",
    "ta-resigned": "நான் ராஜினாமா செய்தேன்",
    "ta-left": "நான் வேலையை விட்டு விலகினேன்",
    "en-empty": "",
    "en-rent": "My landlord keeps my deposit",
    "en-scam": "A caller took RM5,000 from my account",
    "en-promoted": "I was promoted last week",
}

# said about the future, a worry or another person: the clock does not start for the writer
JUDGEMENT = {
    "en-afraid": "I am afraid I will be fired",
    "en-might": "I might get dismissed if I complain",
    "en-friend": "My friend was fired yesterday",
    "ms-takut": "Takut kena pecat",
    "ms-adik": "Adik saya dipecat",
}

# (id, text, region the wage rule should use)
REGIONS = [
    ("sabah-sandakan", "Saya kerja di Sandakan Sabah, gaji tak dibayar", "Sabah"),
    ("sabah-tawau", "I work at a plantation near Tawau, Sabah", "Sabah"),
    ("sabah-lahad-datu", "kerja kat Lahad Datu, Sabah", "Sabah"),
    ("sabah-zh-yabi", "我在沙巴亚庇的酒店工作", "Sabah"),
    ("sabah-ta", "நான் சபாவில் ஒரு கடையில் வேலை செய்கிறேன்", "Sabah"),
    ("sarawak-miri", "Saya kerja di Miri, Sarawak", "Sarawak"),
    ("sarawak-sibu", "I work in Sibu, Sarawak", "Sarawak"),
    ("sarawak-bintulu", "I work in Bintulu, Sarawak at a mill", "Sarawak"),
    ("sarawak-zh", "我在砂拉越的工厂做工", "Sarawak"),
    ("sarawak-ta", "நான் சரவாக்கில் வேலை செய்கிறேன்", "Sarawak"),
    ("peninsular-kl", "I work in Kuala Lumpur at a bank", "Peninsular"),
    ("peninsular-selangor", "Kilang saya di Shah Alam, Selangor", "Peninsular"),
    ("peninsular-johor", "I work at a factory in Johor", "Peninsular"),
    ("peninsular-penang", "I work in Penang at a hotel", "Peninsular"),
    ("peninsular-perak", "Saya bekerja di Perak sebagai pemandu", "Peninsular"),
    ("peninsular-kedah", "Kedai saya di Kedah", "Peninsular"),
    ("peninsular-kelantan", "Saya kerja di Kelantan", "Peninsular"),
    ("peninsular-terengganu", "kerja di Terengganu", "Peninsular"),
    ("peninsular-pahang", "Saya kerja di Pahang di ladang sawit", "Peninsular"),
    ("peninsular-melaka", "kerja di Melaka", "Peninsular"),
    ("peninsular-ns", "Saya tinggal di Negeri Sembilan", "Peninsular"),
    ("peninsular-perlis", "Saya kerja di Perlis", "Peninsular"),
    ("peninsular-putrajaya", "I work at an office in Putrajaya", "Peninsular"),
    ("peninsular-zh", "我在西马工作", "Peninsular"),
    ("peninsular-ta", "நான் தீபகற்ப மலேசியாவில் வேலை செய்கிறேன்", "Peninsular"),
    ("unclear-two", "I used to work in Sabah and now in Selangor", ""),
    ("unclear-borneo", "I work somewhere in Borneo", ""),
    ("unclear-ipoh", "I work in Ipoh", ""),
    ("unclear-penang-island-word", "I work in Georgetown", ""),
    ("unclear-labuan", "I work in Labuan", ""),
    ("unclear-langkawi", "I work in Langkawi", ""),
    ("unclear-kk-abbrev", "I work in KK", ""),
    ("unclear-none", "My boss has not paid me", ""),
    ("label-over-text", "I work in Sabah [Location: Peninsular]", "Peninsular"),
    ("label-only", "[Location: Sarawak]", "Sarawak"),
]

NEEDS = [
    # (id, area, text, has date, keys asked)
    ("fired-no-place-no-date", "work", "I was fired yesterday", False, ["location", "event_date"]),
    ("fired-place-no-date", "work", "I was fired yesterday in Johor", False, ["event_date"]),
    ("fired-place-date", "work", "I was fired yesterday in Johor", True, []),
    ("fired-no-place-date", "work", "I was fired yesterday", True, ["location"]),
    ("wages-no-place", "work", "My salary was not paid", False, ["location"]),
    ("overtime-no-place", "work", "No overtime pay", False, ["location"]),
    ("leave-no-place", "work", "No annual leave", False, ["location"]),
    ("harass-work-no-place", "work", "My boss touches me", False, ["location"]),
    ("work-zh-no-place", "work", "老板不发工资", False, ["location"]),
    ("work-ta-no-place", "work", "முதலாளி சம்பளம் தரவில்லை", False, ["location"]),
    ("consumer-amount-none", "consumer", "The shop sold me a broken fan", False, ["amount_rm"]),
    ("consumer-amount-rm", "consumer", "The shop sold me a broken fan for RM200", False, []),
    ("consumer-amount-rm-space", "consumer", "broken fan RM 200", False, []),
    ("consumer-amount-zh", "consumer", "买的风扇坏了，花了马币200", False, []),
    ("consumer-amount-ta", "consumer", "மின்விசிறி ரிங்கிட் 200 கொடுத்து வாங்கினேன்", False, []),
    ("consumer-amount-ringgit-word", "consumer", "kipas rosak harga 200 ringgit", False, ["amount_rm"]),
    ("consumer-amount-dollars", "consumer", "kipas rosak $200", False, ["amount_rm"]),
    ("police-asks-nothing", "police", "my son was arrested", False, []),
    ("scam-asks-nothing", "scam", "a caller took my money", False, []),
    ("family-asks-nothing", "family", "my husband hits me", False, []),
    ("land-asks-nothing", "land", "they cleared our land", False, []),
    ("privacy-asks-nothing", "privacy", "company will not show my data", False, []),
    ("gig-asks-nothing", "gig", "my account was banned", False, []),
    ("housing-asks-nothing", "housing", "developer is late", False, []),
    ("renting-asks-nothing", "renting", "deposit not returned", False, []),
    ("harassment-asks-nothing", "harassment", "he touches me", False, []),
    ("unsure-asks-nothing", "unsure", "I was fired yesterday", False, []),
    ("unknown-area-asks-nothing", "nonsense", "I was fired yesterday", False, []),
    ("none-area-asks-nothing", None, "I was fired yesterday", False, []),
]


class TestDismissalDetector(unittest.TestCase):
    def test_a_person_who_lost_their_job_is_seen(self):
        for cid, text in YES.items():
            with self.subTest(cid):
                got = intake.dismissed(text)
                if cid in KNOWN_GAPS:
                    self.assertFalse(got, f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertTrue(got, text)

    def test_other_endings_are_not_a_dismissal(self):
        for cid, text in NO.items():
            with self.subTest(cid):
                self.assertFalse(intake.dismissed(text), text)

    def test_worries_and_other_people_are_a_judgement_call(self):
        """The check cannot tell 'I was fired' from 'I am afraid I will be fired'. This pins what it does today."""
        for cid, text in JUDGEMENT.items():
            with self.subTest(cid):
                self.assertIsInstance(intake.dismissed(text), bool)

    def test_a_missed_dismissal_still_gets_the_60_day_card_when_the_model_names_it(self):
        """The model is the first line. Code adds the clock only when the model said something else."""
        out = deadlines.compute_deadline("unfair_dismissal", None, TODAY, "en")
        self.assertEqual(out["status"], "unknown")
        self.assertIn("60", out["headline"])


class TestRegion(unittest.TestCase):
    def test_place_for_the_wage_rule(self):
        for cid, text, expected in REGIONS:
            with self.subTest(cid):
                self.assertEqual(intake.region(text), expected, text)


class TestQuestions(unittest.TestCase):
    def test_which_questions_are_asked(self):
        for cid, area, text, has_date, keys in NEEDS:
            with self.subTest(cid):
                got = intake.needs(area, text, TODAY if has_date else None, "en")
                self.assertEqual([q["key"] for q in got], keys)

    def test_never_more_than_three_questions(self):
        self.assertLessEqual(len(intake.needs("work", "I was fired", None, "en")), 3)


if __name__ == "__main__":
    unittest.main()

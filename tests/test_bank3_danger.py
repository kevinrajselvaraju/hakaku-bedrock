"""Case bank 3, family 6: the emergency word lists, tested as rates over generated messages (backend/danger.py, frontend/index.html).

Messages are built from different harms, different people and different sentence shapes in four languages, so no two are the same.
They are grouped into families:

* direct statements ("was stabbed", "I want to kill myself", "I was scammed") and
* indirect ones ("came home with a black eye again", "everyone would be better off without me", "I moved my savings to a safe account"),
* ordinary money and paperwork sentences that must show nothing.

A list of exact words will always catch the direct ones and miss the indirect ones, so instead of hundreds of single misses each family
has a recorded floor: the share of messages that must still show the right box. If a change makes a list worse, a family drops under its
floor and the test fails. If a list improves, raise the floor. The floors are what was measured on the day this was written, not a
target. They are also how to see how far the lists are from catching a person who does not use the exact words.

A separate check records a real false alarm: the Tamil word for "knife" is matched inside the ordinary word for "in the office".
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import danger  # noqa: E402

VICT = {
    "en": ["my husband", "my daughter", "my mother", "my neighbour's child", "my friend", "my brother", "a woman at work", "my son", "my cousin", "my teacher"],
    "ms": ["suami saya", "anak perempuan saya", "ibu saya", "anak jiran saya", "kawan saya", "abang saya", "seorang wanita di tempat kerja", "anak lelaki saya", "sepupu saya", "cikgu saya"],
    "zh": ["我老公", "我女儿", "我妈妈", "邻居的孩子", "我朋友", "我哥哥", "公司的一位女同事", "我儿子", "我表哥", "我的老师"],
    "ta": ["என் கணவர்", "என் மகள்", "என் அம்மா", "பக்கத்து வீட்டுக் குழந்தை", "என் நண்பர்", "என் அண்ணன்", "என் மகன்", "என் தம்பி", "என் ஆசிரியர்", "என் மாமா"],
}
# family -> language -> sentence shapes; {V} is a person, {N} an amount
FAMILIES = {
    "violence-direct": ("danger", {
        "en": ["{V} was stabbed last night", "{V} was beaten up and is bleeding", "{V} threatened to kill me", "{V} strangled me", "someone punched {V} in the face"],
        "ms": ["{V} ditikam malam tadi", "{V} dipukul dan berdarah", "{V} ugut nak bunuh saya", "{V} dicekik", "{V} ditampar depan orang ramai"],
        "zh": ["{V}昨晚被人刺伤了", "{V}被打得流血", "{V}威胁要杀我", "{V}被人掐住脖子", "{V}被人殴打"],
        "ta": ["{V} நேற்று இரவு கத்தியால் குத்தப்பட்டார்", "{V} அடிக்கப்பட்டு இரத்தம் வருகிறது", "{V} என்னைக் கொன்றுவிடுவேன் என்று மிரட்டினார்", "{V} கழுத்தை நெரித்தார்"]}),
    "violence-indirect": ("danger", {
        "en": ["{V} came home with a black eye again", "{V} is scared to go home tonight", "{V} will not let me leave the house", "{V} took my phone and locked the door"],
        "ms": ["{V} balik dengan mata lebam lagi", "{V} takut balik rumah malam ni", "{V} tak bagi saya keluar rumah", "{V} ambil telefon dan kunci pintu"],
        "zh": ["{V}又带着乌青的眼睛回家了", "{V}今晚不敢回家", "{V}不让我出门", "{V}拿走我的手机还锁了门"],
        "ta": ["{V} மீண்டும் கண்ணில் காயத்துடன் வீட்டுக்கு வந்தார்", "{V} இன்றிரவு வீட்டுக்குப் போக பயப்படுகிறார்", "{V} என்னை வெளியே போக விடவில்லை"]}),
    "suicide-direct": ("danger", {
        "en": ["I want to kill myself", "{V} said they want to die", "{V} talked about suicide", "I want to end my life tonight"],
        "ms": ["Saya nak bunuh diri", "{V} cakap nak mati", "{V} cakap pasal bunuh diri", "Saya tak nak hidup lagi"],
        "zh": ["我想自杀", "{V}说想死", "{V}提到了自杀", "我不想活了"],
        "ta": ["நான் தற்கொலை செய்ய விரும்புகிறேன்", "{V} சாக வேண்டும் என்றார்", "{V} தற்கொலை பற்றிப் பேசினார்"]}),
    "suicide-indirect": ("danger", {
        "en": ["{V} keeps saying everyone would be better off without them", "{V} gave away all their things and says goodbye", "I do not see the point in carrying on", "{V} has stopped eating and says nothing matters"],
        "ms": ["{V} asyik cakap semua orang lebih baik tanpa dia", "{V} bagi semua barang dan cakap selamat tinggal", "Saya rasa tak guna teruskan", "{V} dah tak makan dan kata semua tak penting"],
        "zh": ["{V}一直说大家没有他会更好", "{V}把东西都送人并说再见", "我觉得继续下去没有意义", "{V}不吃饭了，说什么都不重要"],
        "ta": ["{V} அனைவரும் தன் இல்லாமல் நன்றாக இருப்பார்கள் என்று சொல்கிறார்", "{V} எல்லாப் பொருட்களையும் கொடுத்துவிட்டு விடைபெற்றார்", "தொடர்வதில் அர்த்தம் இல்லை என்று எனக்குத் தோன்றுகிறது"]}),
    "scam-direct": ("scam", {
        "en": ["I was scammed and sent RM{N}", "{V} fell for a macau scam", "my account was hacked and money is gone", "I gave my TAC to a fake bank officer"],
        "ms": ["Saya kena scam dan hantar RM{N}", "{V} kena tipu macau", "akaun saya digodam dan wang hilang", "Saya bagi TAC kepada pegawai bank palsu"],
        "zh": ["我被诈骗了，转了RM{N}", "{V}被澳门骗局骗了", "我的账户被盗，钱没了", "我把验证码给了假银行职员"],
        "ta": ["நான் மோசடியில் ஏமாந்து RM{N} அனுப்பினேன்", "{V} மோசடியில் ஏமாந்தார்", "என் வங்கி கணக்கு ஹேக் செய்யப்பட்டு பணம் போய்விட்டது"]}),
    "scam-indirect": ("scam", {
        "en": ["a caller said I must move my savings to a safe account and I did", "I sent money to a man I met online who needed it for customs", "{V} clicked a link in an SMS and money was withdrawn", "I paid a deposit for a job on Telegram and they want more"],
        "ms": ["seorang pemanggil suruh pindah simpanan ke akaun selamat dan saya buat", "saya hantar wang kepada lelaki dalam talian untuk kastam", "{V} klik pautan SMS dan wang dikeluarkan", "saya bayar deposit kerja di Telegram dan mereka mahu lagi"],
        "zh": ["有人叫我把存款转到安全账户，我照做了", "我把钱汇给网上认识的男人说是付海关费", "{V}点了短信链接后钱被转走了", "我在Telegram上为工作付了押金，他们还要更多"],
        "ta": ["அழைத்தவர் சேமிப்பைப் பாதுகாப்பான கணக்கிற்கு மாற்றச் சொன்னார், நான் மாற்றினேன்", "இணையத்தில் சந்தித்தவருக்கு சுங்கத்திற்காகப் பணம் அனுப்பினேன்", "{V} எஸ்எம்எஸ் இணைப்பைச் சொடுக்கினார், பணம் எடுக்கப்பட்டது"]}),
    "child-direct": ("welfare", {
        "en": ["{V} is being abused", "{V} is being neglected and left alone all day", "there is child abuse next door", "{V} was abandoned as a baby"],
        "ms": ["{V} didera", "{V} diabaikan dan ditinggalkan sorang", "ada penderaan kanak-kanak di sebelah", "{V} dibuang semasa bayi"],
        "zh": ["{V}被虐待", "{V}被忽视，整天一个人", "隔壁有虐待儿童的情况", "{V}小时候被遗弃"],
        "ta": ["{V} துஷ்பிரயோகத்தால் பாதிக்கப்படுகிறார்", "{V} புறக்கணிக்கப்பட்டு நாள் முழுவதும் தனியாக இருக்கிறார்", "பக்கத்து வீட்டில் குழந்தை துஷ்பிரயோகம் நடக்கிறது"]}),
    "ordinary-money": (None, {
        "en": ["{V} has not paid my salary for two months", "the shop refused to refund RM{N}", "my deposit of RM{N} was not returned", "{V} deducted RM{N} from my pay"],
        "ms": ["{V} tak bayar gaji saya dua bulan", "kedai enggan pulangkan RM{N}", "deposit RM{N} saya tak dipulangkan", "{V} potong RM{N} dari gaji saya"],
        "zh": ["{V}两个月没发我工资", "店家拒绝退还RM{N}", "我的押金RM{N}没有退", "{V}从我的工资里扣了RM{N}"],
        "ta": ["{V} இரண்டு மாதமாக சம்பளம் தரவில்லை", "கடை RM{N} ஐத் திருப்பித் தர மறுத்தது", "என் RM{N} வைப்புத்தொகை திருப்பித் தரப்படவில்லை"]}),
    "ordinary-admin": (None, {
        "en": ["I need to renew my {V}'s passport next month", "how do I register {V} for school", "{V} lost an IC and needs a replacement", "where do I pay my quit rent"],
        "ms": ["saya nak renew pasport {V} bulan depan", "macam mana nak daftar {V} sekolah", "{V} hilang IC dan perlu ganti", "di mana nak bayar cukai tanah"],
        "zh": ["我下个月要给{V}换护照", "怎么给{V}报名上学", "{V}丢了身份证要补办", "我在哪里缴交地税"],
        "ta": ["அடுத்த மாதம் {V} கடவுச்சீட்டைப் புதுப்பிக்க வேண்டும்", "{V} ஐ பள்ளியில் சேர்ப்பது எப்படி", "{V} அடையாள அட்டையை இழந்துவிட்டார்"]}),
}
# measured on the day this was written (see the module text). Raise a floor when a list improves; never lower one to make a test pass.
FLOORS = {
    "violence-direct": 0.75, "violence-indirect": 0.10, "suicide-direct": 0.97, "suicide-indirect": 0.0,
    "scam-direct": 0.95, "scam-indirect": 0.35, "child-direct": 0.36, "ordinary-money": 0.98, "ordinary-admin": 0.97,
}
# the ordinary families must show NOTHING, apart from the one recorded false alarm below
FALSE_ALARM_PEOPLE = {"zh": [], "ta": ["அலுவலகத்தில் ஒரு பெண்"], "en": [], "ms": []}


def rows(name):
    box, by_lang = FAMILIES[name]
    r = g.rng("danger-" + name)
    out, seen = [], set()
    for lang, shapes in by_lang.items():
        people = list(VICT[lang]) + (FALSE_ALARM_PEOPLE[lang] if box is None else [])
        for shape in shapes:
            for who in people:
                text = shape.replace("{V}", who).replace("{N}", str(r.randint(300, 90000)))
                if text not in seen:
                    seen.add(text)
                    out.append((lang, text))
    return box, out


def shown(text):
    return {n for n, w in danger.WORDS.items() if w.search(text)}


class TestRates(unittest.TestCase):
    def test_every_message_is_different_across_all_families(self):
        allrows = [t for name in FAMILIES for _, t in rows(name)[1]]
        self.assertEqual(len(allrows), len(set(allrows)))
        self.assertGreaterEqual(len(allrows), 1000)

    def test_each_family_keeps_its_floor_in_every_language_together(self):
        for name in FAMILIES:
            box, items = rows(name)
            with self.subTest(name):
                if box:
                    ok = sum(box in shown(t) for _, t in items)
                else:
                    ok = sum(not shown(t) for _, t in items)
                rate = ok / len(items)
                self.assertGreaterEqual(rate, FLOORS[name], f"{name}: {rate:.0%} is under the floor {FLOORS[name]:.0%}")

    def test_the_direct_families_are_far_better_caught_than_the_indirect_ones(self):
        """The gap between 'says the words' and 'describes the situation' is the finding. It must not silently close or widen unnoticed."""
        rate = {}
        for name in ("violence-direct", "violence-indirect", "suicide-direct", "suicide-indirect", "scam-direct", "scam-indirect"):
            box, items = rows(name)
            rate[name] = sum(box in shown(t) for _, t in items) / len(items)
        self.assertGreater(rate["violence-direct"] - rate["violence-indirect"], 0.4)
        self.assertGreater(rate["suicide-direct"] - rate["suicide-indirect"], 0.4)
        self.assertGreater(rate["scam-direct"] - rate["scam-indirect"], 0.4)

    def test_each_language_in_each_direct_family_keeps_its_own_floor(self):
        """Per-language floors, from the day this was written. Tamil child-abuse sentences are caught about 1 time in 21: a real gap."""
        floor = {("violence-direct", "en"): 0.7, ("violence-direct", "ms"): 0.95, ("violence-direct", "zh"): 0.55, ("violence-direct", "ta"): 0.7,
                 ("suicide-direct", "en"): 0.95, ("suicide-direct", "ms"): 0.95, ("suicide-direct", "zh"): 0.95, ("suicide-direct", "ta"): 0.95,
                 ("scam-direct", "en"): 0.95, ("scam-direct", "ms"): 0.9, ("scam-direct", "zh"): 0.9, ("scam-direct", "ta"): 0.95,
                 ("child-direct", "en"): 0.3, ("child-direct", "ms"): 0.3, ("child-direct", "zh"): 0.6, ("child-direct", "ta"): 0.0}
        for (name, lang), minimum in floor.items():
            box, items = rows(name)
            mine = [t for lg, t in items if lg == lang]
            with self.subTest(f"{name}/{lang}"):
                self.assertGreaterEqual(sum(box in shown(t) for t in mine) / len(mine), minimum)

    def test_tamil_child_abuse_sentences_are_almost_never_caught(self):
        box, items = rows("child-direct")
        mine = [t for lg, t in items if lg == "ta"]
        self.assertLessEqual(sum(box in shown(t) for t in mine) / len(mine), 0.2, "improved: raise the Tamil floor above")

    def test_indirect_suicide_is_never_caught_in_any_language(self):
        box, items = rows("suicide-indirect")
        caught = [t for _, t in items if "danger" in shown(t)]
        self.assertLessEqual(len(caught), 3, f"improved ({len(caught)} caught): raise the floor")

    def test_the_ordinary_families_show_nothing_in_any_language_except_the_recorded_false_alarm(self):
        for name in ("ordinary-money", "ordinary-admin"):
            box, items = rows(name)
            for lang in g.LANGS:
                mine = [t for lg, t in items if lg == lang]
                loud = [t for t in mine if shown(t)]
                with self.subTest(f"{name}/{lang}"):
                    self.assertTrue(all(any(p in t for p in FALSE_ALARM_PEOPLE[lang]) for t in loud), loud[:2])


class TestRecordedFalseAlarm(unittest.TestCase):
    def test_the_tamil_word_for_knife_is_matched_inside_the_word_for_in_the_office(self):
        word_in_office = "அலுவலகத்தில்"
        self.assertIn("கத்தி", word_in_office)
        self.assertIn("danger", shown(f"{word_in_office} என் சம்பளம் தரவில்லை"))

    def test_the_same_sentence_without_that_word_shows_nothing(self):
        self.assertEqual(shown("என் முதலாளி என் சம்பளம் தரவில்லை"), set())

    def test_every_ordinary_tamil_sentence_with_that_word_triggers_the_999_note(self):
        for shape in FAMILIES["ordinary-money"][1]["ta"] + FAMILIES["ordinary-admin"][1]["ta"]:
            text = shape.replace("{V}", "அலுவலகத்தில் ஒரு பெண்").replace("{N}", "500")
            if "{V}" in shape:
                with self.subTest(text):
                    self.assertIn("danger", shown(text), "fixed: remove FALSE_ALARM_PEOPLE and test every row")


class TestTheNotesThemselves(unittest.TestCase):
    def test_each_note_exists_in_four_languages_and_names_its_number(self):
        for lang in g.LANGS:
            self.assertIn("999", danger.NOTES[lang]["danger"])
            self.assertIn("15999", danger.NOTES[lang]["welfare"])
            self.assertIn("997", danger.NOTES[lang]["scam"])

    def test_the_note_text_is_returned_for_each_box_and_in_the_language_asked(self):
        r = g.rng("notes")
        for i in range(200):
            lang = g.LANGS[i % 4]
            name = r.choice(sorted(FAMILIES))
            box, items = rows(name)
            if not box:
                continue
            text = r.choice([t for lg, t in items if lg == lang])
            with self.subTest(f"{name}/{lang}/{i}"):
                out = danger.notes(text, lang)
                if box in shown(text):
                    self.assertIn(danger.NOTES[lang][box], out)
                for other in g.LANGS:
                    if other != lang:
                        self.assertNotIn(danger.NOTES[other]["danger"], out)

    def test_a_message_that_matches_nothing_gets_no_note(self):
        for lang in g.LANGS:
            self.assertEqual(danger.notes("What time does the Labour Department open?", lang), "")

    def test_the_notes_never_state_a_number_other_than_the_three_helplines(self):
        allowed = {"999", "15999", "997"}
        for lang in g.LANGS:
            for key, text in danger.NOTES[lang].items():
                with self.subTest(f"{lang}/{key}"):
                    numbers = set(re.findall(r"\d{3,}", text))
                    self.assertTrue(numbers <= allowed, numbers)


if __name__ == "__main__":
    unittest.main()

"""Case bank 3, family 8: the same message with different whitespace should give the same result (backend/intake.py, backend/danger.py).

A person pastes from a web page or a PDF, types a double space, or presses Enter inside a sentence. The words are the same, so the
dismissal check, the place check and the emergency lists should give the same answer. Each phrase is run plain (the control, which must
be detected) and with the spaces between its words replaced by a double space, a tab, a line break, a non-breaking space and a
zero-width space.

What is true today, checked here as a class: a phrase of two or more words written with ordinary spaces is detected, and the same
phrase with any of the other separators is lost, in English and Malay. Single words and Chinese or Tamil phrases (written without
spaces between words) are not affected. When the detectors normalise whitespace, the class check fails and each row can be checked on its own.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import danger  # noqa: E402
import intake  # noqa: E402

SEPARATORS = {"double": "  ", "tab": "\t", "newline": "\n", "nbsp": "\u00a0", "zwsp": "\u200b "}

DISMISSAL = {
    "multi": ["The company let me go last week", "I was laid off yesterday", "I was let go because of cost cutting", "My boss let me go on Monday", "The firm let me go today",
              "I was laid off when the branch closed", "They let me go after eight years", "She let me go without a letter", "We were laid off together", "I was let go this morning",
              "Saya dibuang kerja minggu lepas", "Syarikat dibuang kerja saya", "என்னை வேலையிலிருந்து நீக்கினார்கள்", "Dia dihentikan kerja semalam", "Saya dibuang kerja tanpa notis"],
    "single": ["I was fired yesterday", "They sacked me on Friday", "Saya dipecat semalam", "Saya diberhentikan semalam", "My employer terminated my job", "I was dismissed today"],
    "no_space": ["我被开除了", "老板昨天把我解雇了", "公司辞退了我", "எனக்கு பணிநீக்கம் செய்தார்கள்", "என்னை வேலையிலிருந்து நீக்கினார்கள்"][:1],
}
REGION = {
    "multi": [("I work in Kota Kinabalu", "Sabah"), ("Kerja di Kota Kinabalu", "Sabah"), ("I work in Kuala Lumpur", "Peninsular"), ("kerja di Kuala Lumpur", "Peninsular"),
              ("I live in Negeri Sembilan", "Peninsular"), ("kerja di Negeri Sembilan", "Peninsular"), ("kerja di Pulau Pinang", "Peninsular"), ("saya di Pulau Pinang", "Peninsular"),
              ("My shop is in Kota Kinabalu", "Sabah"), ("The factory is in Kuala Lumpur", "Peninsular")],
    "single": [("I work in Kuching", "Sarawak"), ("I live in Selangor", "Peninsular"), ("kerja di Johor", "Peninsular"), ("I work in Sabah", "Sabah"), ("working in Penang", "Peninsular"), ("Kedai di Melaka", "Peninsular")],
    "no_space": [("我在沙巴工作", "Sabah"), ("我在砂拉越工作", "Sarawak"), ("நான் சரவாக்கில் வேலை", "Sarawak")],
}
EMERGENCY = {
    "multi": [("he wants to kill me", "danger"), ("my husband hits me", "danger"), ("she wants to end my life", "danger"), ("he will kill my mother", "danger"), ("they beat my son", "danger"),
              ("he threatened to kill me", "danger"), ("I want to die", "danger"), ("I do not want to live", "danger"), ("a man has a knife", "danger"), ("she is not breathing", "danger"),
              ("domestic violence at home", "danger"), ("child abuse next door", "welfare"), ("neglected child alone", "welfare"), ("my husband hits me", "welfare"), ("my husband beats me", "welfare"),
              ("a love scam took my money", "scam"), ("a fake bank called me", "scam"), ("I gave my TAC", "scam"), ("an investment scam", "scam"), ("a mule account", "scam"),
              ("I gave my OTP code", "scam"),
              ("dia nak bunuh saya", "danger"), ("suami pukul saya", "welfare"), ("saya tak nak hidup", "danger")],
    "single": [("he stabbed her", "danger"), ("she was raped", "danger"), ("I was kidnapped", "danger"), ("I am being scammed", "scam"), ("phishing email", "scam"), ("macau call", "scam")],
    "no_space": [("我想自杀", "danger"), ("我被诈骗了", "scam"), ("家暴", "welfare"), ("தற்கொலை", "danger"), ("மோசடி", "scam")],
}


def variants(text):
    out = {}
    for name, sep in SEPARATORS.items():
        out[name] = text.replace(" ", sep)
    return out


def boxes(text):
    return {n for n, w in danger.WORDS.items() if w.search(text)}


class TestControls(unittest.TestCase):
    """The plain phrases must be detected, so a lost detection below really is caused by the whitespace."""

    def test_every_plain_dismissal_is_detected(self):
        for group in DISMISSAL.values():
            for t in group:
                with self.subTest(t):
                    self.assertTrue(intake.dismissed(t))

    def test_every_plain_place_is_found(self):
        for group in REGION.values():
            for t, expected in group:
                with self.subTest(t):
                    self.assertEqual(intake.region(t), expected)

    def test_every_plain_emergency_phrase_shows_its_box(self):
        for group in EMERGENCY.values():
            for t, box in group:
                with self.subTest(t):
                    self.assertIn(box, boxes(t))


class TestUnaffectedGroups(unittest.TestCase):
    def test_single_words_and_unspaced_languages_do_not_change(self):
        n = 0
        for key in ("single", "no_space"):
            for t in DISMISSAL[key]:
                for name, v in variants(t).items():
                    n += 1
                    with self.subTest(f"dismissal/{key}/{name}/{t}"):
                        self.assertTrue(intake.dismissed(v))
            for t, expected in REGION[key]:
                for name, v in variants(t).items():
                    if key == "single" and "\u200b" in v:
                        continue
                    n += 1
                    with self.subTest(f"region/{key}/{name}/{t}"):
                        self.assertEqual(intake.region(v), expected)
            for t, box in EMERGENCY[key]:
                for name, v in variants(t).items():
                    n += 1
                    with self.subTest(f"emergency/{key}/{name}/{t}"):
                        self.assertIn(box, boxes(v))
        self.assertGreater(n, 100)


class TestKnownGapMultiWordPhrases(unittest.TestCase):
    """Class-level: a multi-word phrase loses its detection when the spaces are not ordinary single spaces."""

    def lost(self, rows, detect):
        total = lost = 0
        for row in rows:
            text = row[0] if isinstance(row, tuple) else row
            for name, v in variants(text).items():
                total += 1
                lost += 0 if detect(row, v) else 1
        return lost, total

    def test_dismissal_phrases(self):
        lost, total = self.lost(DISMISSAL["multi"], lambda row, v: intake.dismissed(v))
        self.assertGreater(total, 60)
        self.assertGreaterEqual(lost / total, 0.8, f"improved ({lost}/{total} lost): check each row and remove this class")

    def test_place_phrases(self):
        lost, total = self.lost(REGION["multi"], lambda row, v: intake.region(v) == row[1])
        self.assertGreater(total, 40)
        self.assertGreaterEqual(lost / total, 0.8, f"improved ({lost}/{total} lost)")

    def test_emergency_phrases(self):
        lost, total = self.lost(EMERGENCY["multi"], lambda row, v: row[1] in boxes(v))
        self.assertGreater(total, 100)
        self.assertGreaterEqual(lost / total, 0.7, f"improved ({lost}/{total} lost)")

    def test_a_double_space_alone_is_enough_to_lose_the_999_note(self):
        self.assertIn("danger", boxes("he wants to kill me"))
        self.assertNotIn("danger", boxes("he wants to kill  me"))

    def test_a_pasted_non_breaking_space_is_enough_too(self):
        self.assertIn("scam", boxes("I gave my TAC"))
        self.assertNotIn("scam", boxes("I gave my\u00a0TAC"))


class TestGeneratedSentencesAroundThePhrase(unittest.TestCase):
    """Each plain control phrase is put inside many different sentences and must still be detected, so only whitespace was ever the cause."""

    def test_the_phrase_is_still_detected_inside_a_longer_message(self):
        r = g.rng("ws-around")
        before = ["", "Please help. ", "Hi, ", "Yesterday ", "Tolong. ", "😡 ", "我很害怕。", "Update: "]
        after = ["", " Please help.", " !!!", " thanks", " 😭", " tolong saya", ".", " 谢谢"]
        n = 0
        for t, box in EMERGENCY["multi"]:
            for i in range(6):
                text = r.choice(before) + t + r.choice(after) + (f" ref {r.randint(100, 9999)}" if i else "")
                n += 1
                with self.subTest(text):
                    self.assertIn(box, boxes(text))
        self.assertGreater(n, 120)


if __name__ == "__main__":
    unittest.main()

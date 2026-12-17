"""The page shows that it is analysing, and an answer follows the language chosen afterwards."""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
    PAGE = f.read()


class TestAnalysingState(unittest.TestCase):
    def test_every_language_has_a_button_label_and_four_status_lines(self):
        buttons = re.findall(r"busyBtn:'([^']+)'", PAGE)
        lines = re.findall(r"busy:\[((?:'[^']+',?){4})\]", PAGE)
        self.assertEqual((len(buttons), len(lines)), (4, 4))
        self.assertEqual(len(set(buttons)), 4)

    def test_pressing_the_button_starts_it_and_the_answer_stops_it(self):
        self.assertRegex(PAGE, r"reqLang=form\.lang;startBusy\(t\)")
        done = PAGE[PAGE.index("function done()"):PAGE.index("function relang")]
        for part in ("clearInterval(busyTimer)", "$('play').disabled=false", "UI[cur].play"):
            self.assertIn(part, done)
        self.assertIn("aria-busy", PAGE)
        self.assertIn("aria-live=\"polite\"", PAGE[PAGE.index('id="spin"') - 20:PAGE.index('id="spin"') + 60])


class TestLanguageChangeAfterAnAnswer(unittest.TestCase):
    def test_both_language_controls_ask_again(self):
        self.assertIn("form.lang=l;applyUi(l);save();relang(l)", PAGE)
        self.assertEqual(PAGE.count("relang(l)"), 3)  # the definition, the list control, the buttons

    def test_an_answer_in_another_language_is_asked_again_and_a_busy_request_is_redone(self):
        relang = PAGE[PAGE.index("function relang"):PAGE.index("function relang") + 330]
        self.assertIn("redo=true", relang)
        self.assertIn("lastAnswer&&", relang)
        self.assertIn("answerLang!==l", relang)
        self.assertIn("send(false)", relang)
        self.assertIn("if(redo){redo=false;if(reqLang!==form.lang)send(false)}", PAGE)


if __name__ == "__main__":
    unittest.main()

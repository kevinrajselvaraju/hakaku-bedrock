"""The page shows that it is analysing, and an answer follows the language chosen afterwards."""
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
    PAGE = f.read()


class TestAnalysingState(unittest.TestCase):
    def test_every_language_has_every_loading_string(self):
        self.assertEqual(len(re.findall(r"busyBtn:'([^']+)'", PAGE)), 4)
        for key, count in (("busy", 4), ("busySteps", 4), ("busyTip", 3)):
            lists = re.findall(key + r":\[((?:'[^']+',?)+)\]", PAGE)
            self.assertEqual(len(lists), 4, key)
            for one in lists:
                self.assertEqual(len(re.findall(r"'[^']+'", one)), count, key)
        self.assertEqual(len(set(re.findall(r"busyCancel:'([^']+)'", PAGE))), 4)

    def test_the_ring_cannot_style_the_placeholder_blocks_again(self):
        # `.spin i` once matched the shimmering placeholder blocks too and made them look broken.
        self.assertNotIn(".spin i{", PAGE)
        self.assertIn('<div class="ring" aria-hidden="true"></div>', PAGE)

    def test_pressing_the_button_starts_it_and_the_answer_stops_it(self):
        self.assertRegex(PAGE, r"reqLang=form\.lang;startBusy\(t\)")
        done = PAGE[PAGE.index("function done()"):PAGE.index("function relang")]
        for part in ("clearInterval(busyTimer)", "$('play').disabled=false", "UI[cur].play"):
            self.assertIn(part, done)
        self.assertIn("aria-busy", PAGE)

    def test_only_the_status_line_is_announced_and_it_is_not_repainted_when_unchanged(self):
        self.assertIn('id="sline" role="status"', PAGE)
        self.assertNotIn('id="spin" aria-live', PAGE)
        self.assertIn("function put(el,text){if(el.textContent!==text)", PAGE)

    def test_cancel_stops_waiting_and_shows_no_sample_answer(self):
        self.assertIn("$('cancel').onclick=function(){cancelled=true;redo=false;if(curCtl)curCtl.abort()}", PAGE)
        self.assertIn("cancelled?0:fallback(s)", PAGE)
        self.assertIn("cancelled?0:askPlain(s,payload)", PAGE)
        self.assertEqual(PAGE.count("curCtl=new AbortController()"), 2)
        self.assertIn('id="cancel"', PAGE)

    def test_motion_is_switched_off_for_people_who_ask_for_less(self):
        self.assertRegex(PAGE, r"prefers-reduced-motion:reduce\)\{\.spin::before\{display:none\}\.spin \.ring,\.spin \.ring::before,\.spin \.ring::after[^}]*animation:none")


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

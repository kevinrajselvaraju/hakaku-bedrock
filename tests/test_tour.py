"""The guided tour: 7 steps in four languages, keyboard and screen-reader support, offline sample answer."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
        return f.read()


class TestTour(unittest.TestCase):
    def setUp(self):
        self.js = read("tour.js")
        self.page = read("index.html")

    def test_remembers_that_it_was_offered(self):
        self.assertIn("hakaku_tour_v1", self.js)
        self.assertIn("localStorage", self.js)

    def test_seven_steps_in_four_languages(self):
        for lang in ("en", "ms", "zh", "ta"):
            block = re.search(r"\n    %s: \{.*?\n      s: \[(.*?)\n      \]" % lang, self.js, re.S)
            self.assertTrue(block, lang)
            self.assertEqual(len(re.findall(r"\n        \['", block.group(1) + "\n")), 7, lang)
        self.assertIn("var TARGETS = [", self.js)
        self.assertEqual(len(re.search(r"var TARGETS = \[(.*?)\];", self.js).group(1).split(",")), 7)

    def test_every_target_exists_on_the_home_page(self):
        for sel in re.findall(r"'([#.][\w-]+)(?: p)?'", re.search(r"var TARGETS = \[(.*?)\];", self.js).group(1)):
            name = sel[1:]
            self.assertTrue(('id="%s"' % name) in self.page or ('class="%s"' % name) in self.page or ('class="%s ' % name) in self.page, sel)

    def test_keyboard_and_screen_reader_support(self):
        for needle in ("'ArrowRight'", "'ArrowLeft'", "'Escape'", "'Tab'", 'aria-live', 'aria-modal', "role", "prefers-reduced-motion"):
            self.assertIn(needle, self.js)

    def test_steps_5_to_7_use_the_sample_answer_from_demo(self):
        self.assertIn("demo/work.", self.page)
        self.assertIn("window.hakakuTourHooks", self.page)
        self.assertTrue(os.path.exists(os.path.join(ROOT, "frontend", "demo", "work.en.json")))
        self.assertTrue(os.path.exists(os.path.join(ROOT, "frontend", "demo", "work.ms.json")))

    def test_take_the_tour_button_replays_it(self):
        nav = read("nav.js")
        self.assertIn("hakakuTour.start()", nav)
        self.assertIn("tour=1", nav)
        self.assertIn("tour=1", self.js)

    def test_no_third_party_code_and_cached_offline(self):
        self.assertNotRegex(self.js, r"https?://")
        self.assertIn("'tour.js'", read("sw.js"))
        self.assertIn('<script src="tour.js"></script>', self.page)


if __name__ == "__main__":
    unittest.main()

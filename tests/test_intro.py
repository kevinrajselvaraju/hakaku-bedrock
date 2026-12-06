"""The scales-of-justice intro: once per session, skippable, short, silent and free of third-party code."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
        return f.read()


class TestIntro(unittest.TestCase):
    def setUp(self):
        self.js = read("intro.js")

    def test_runs_once_per_session(self):
        self.assertIn("hakaku_intro_seen", self.js)
        self.assertIn("sessionStorage", self.js)

    def test_loaded_first_on_the_home_page_only(self):
        page = read("index.html")
        self.assertRegex(page, r"<script src=\"intro\.js\" defer></script>")
        for other in ("trust.html", "laws.html", "impact.html", "privacy.html"):
            self.assertNotIn("intro.js", read(other))

    def test_total_time_is_under_3_2_seconds(self):
        total = int(re.search(r"var TOTAL = (\d+);", self.js).group(1))
        self.assertLess(total, 3200)
        self.assertIn("at(TOTAL,", self.js)

    def test_can_be_skipped_by_button_key_and_tap(self):
        for needle in ("in-skip", "'Escape'", "'Enter'", "root.addEventListener('click'", "t.skip"):
            self.assertIn(needle, self.js)

    def test_reduced_motion_and_low_end_get_a_short_fade(self):
        for needle in ("prefers-reduced-motion: reduce", "deviceMemory", "saveData", "duration: fast === false ? 300"):
            self.assertIn(needle, self.js)

    def test_it_is_the_scales_only_and_silent(self):
        for needle in ("in-beam", "in-pan-l", "in-pan-r"):
            self.assertIn(needle, self.js)
        for gone in ("knock", "AudioContext", "in-hex", "in-mote", "burst"):
            self.assertNotIn(gone, self.js)

    def test_four_languages(self):
        for lang in ("en:", "ms:", "zh:", "ta:"):
            self.assertIn(lang, self.js)

    def test_no_third_party_code_and_only_transform_and_opacity_in_the_timeline(self):
        self.assertNotRegex(self.js, r"https?://")
        frames = " ".join(re.findall(r"\[\{[^\]]*\}\]", self.js))
        for prop in ("width:", "height:", "left:", "top:", "filter:", "background"):
            self.assertNotIn(prop, frames)

    def test_cached_for_offline_use(self):
        self.assertIn("'intro.js'", read("sw.js"))


if __name__ == "__main__":
    unittest.main()

"""The logo intro: once per session, skippable, short, quiet by default and free of third-party code."""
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
        fly = int(re.search(r"at\((\d+), fly\)", self.js).group(1))
        end = fly + int(re.search(r"at\((\d+), function \(\) \{ finish\(false\)", self.js).group(1))
        self.assertLess(end, 3200)

    def test_can_be_skipped_by_key_and_tap_and_shows_no_buttons(self):
        for needle in ("'Escape'", "'Enter'", "root.addEventListener('click'"):
            self.assertIn(needle, self.js)
        for gone in ("<button", "in-skip", "in-snd"):
            self.assertNotIn(gone, self.js)

    def test_reduced_motion_and_low_end_get_a_300ms_fade(self):
        for needle in ("prefers-reduced-motion: reduce", "deviceMemory", "saveData", "duration: 300"):
            self.assertIn(needle, self.js)

    def test_logo_builds_itself_then_the_dark_screen_splits_open_and_there_is_no_sound(self):
        self.assertNotIn("AudioContext", self.js)
        for needle in ("m-hex", "m-head", "in-top", "in-bot", "in-rule", "translateY(-101%)", "translateY(101%)"):
            self.assertIn(needle, self.js)
        self.assertNotIn("in-gv", self.js)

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
        self.assertIn("assets/logo.svg", self.js)


if __name__ == "__main__":
    unittest.main()

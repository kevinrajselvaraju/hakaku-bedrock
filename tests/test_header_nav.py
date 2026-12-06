"""One sticky header on every page with a HAK AKU home button, and no larger-text buttons."""
import glob
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class TestHeader(unittest.TestCase):
    def pages(self):
        return glob.glob(os.path.join(ROOT, "frontend", "*.html")) + glob.glob(os.path.join(ROOT, "frontend", "learn", "*.html"))

    def test_every_page_loads_the_shared_header_script(self):
        for path in self.pages():
            self.assertRegex(open(path, encoding="utf-8").read(), r'<script src="(\.\./)?nav\.js"></script>', path)

    def test_home_button_is_a_link_on_the_home_page(self):
        page = read("frontend", "index.html")
        self.assertRegex(page, r'<a class="brand" href="\./">')

    def test_nav_labels_exist_in_four_languages(self):
        js = read("frontend", "nav.js")
        for lang in ("en", "ms", "zh", "ta"):
            block = re.search(r"\b%s: \{[^}]*\}" % lang, js)
            self.assertIsNotNone(block, lang)
            for key in ("home", "check", "laws", "how", "trust", "tour", "menu", "confirm"):
                self.assertIn(key + ":", block.group(0), lang + key)
        self.assertIn("HAK AKU - home", js)
        self.assertIn("Start a new case? Your current answer will be cleared.", js)

    def test_no_larger_text_buttons_anywhere(self):
        for path in self.pages() + [os.path.join(ROOT, "README.md"), os.path.join(ROOT, "frontend", "nav.js")]:
            text = open(path, encoding="utf-8").read()
            for old in ('id="bigger"', "Larger text", "A<sup>+</sup>", "hakaku-big", "bigger text"):
                self.assertNotIn(old, text, os.path.basename(path))
        self.assertNotRegex(read("frontend", "index.html"), r"\bbigger\b")

    def test_header_is_sticky(self):
        self.assertRegex(read("frontend", "glass.css"), r"header\{position:sticky;top:0")


if __name__ == "__main__":
    unittest.main()

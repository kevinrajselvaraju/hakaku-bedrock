"""The home badge must not say 'built in Malaysia': the app runs in the Malaysia region, but AI processing may be abroad."""
import glob
import os
import re
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class TestPrivacyWording(unittest.TestCase):
    def test_old_badge_text_is_gone_everywhere(self):
        files = glob.glob(os.path.join(ROOT, "frontend", "**", "*.html"), recursive=True)
        files += glob.glob(os.path.join(ROOT, "docs", "*.md")) + [os.path.join(ROOT, "README.md")]
        for path in files:
            text = open(path, encoding="utf-8").read()
            for old in ("Built on AWS in Malaysia", "Dibina di AWS di Malaysia", "在马来西亚的 AWS 上构建",
                        "மலேசியாவில் AWS இல் உருவாக்கப்பட்டது"):
                self.assertNotIn(old, text, os.path.basename(path))

    def test_badge_and_note_in_four_languages(self):
        page = read("frontend", "index.html")
        for lang in ("en", "ms", "zh", "ta"):
            block = re.search(r"\n %s:\{.*" % lang, page).group(0)
            self.assertIn("b3:'", block, lang)
            self.assertIn("b3n:'", block, lang)
        self.assertIn("Runs on AWS Malaysia region", page)
        self.assertIn("may be processed outside Malaysia", page)

    def test_pages_agree_on_outside_processing(self):
        self.assertIn("outside Malaysia", read("frontend", "privacy.html"))
        self.assertIn("outside Malaysia", read("frontend", "trust.html"))
        self.assertIn("outside Malaysia", read("README.md"))
        self.assertRegex(read("docs", "DEMO_SCRIPT.md"), r"outside Malaysia")


if __name__ == "__main__":
    unittest.main()

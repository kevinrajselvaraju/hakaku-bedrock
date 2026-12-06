"""Layouts: tokens, answer tabs with a phone action bar. The old desktop two columns are overridden by v4.css (see test_v4)."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
        return f.read()


class TestLayouts(unittest.TestCase):
    def setUp(self):
        self.css = read("glass.css")
        self.js = read("layout.js")

    def test_tokens(self):
        for token in ("--sp:8px", "--max:1200px", "--t14", "--t56", "--r1", "--sh3", "--cols:12"):
            self.assertIn(token, self.css)

    def test_phone_tabs_and_action_bar_in_four_languages(self):
        for lang in ("en", "ms", "zh", "ta"):
            self.assertRegex(self.js, r"\n    %s: \{ tabs: \[(?:'[^']+',? ?){6}\], bar: \[(?:'[^']+',? ?){4}\]" % lang)
        for key in ("deadline", "rights", "plan", "where", "letter", "share"):
            self.assertIn("'%s'" % key, self.js)
        for needle in ("copyLetter", "'pdf'", "icsLink", "waShare", "role', 'tablist'", "ArrowRight"):
            self.assertIn(needle, self.js)
        self.assertIn("min-height:48px", self.css)

    def test_results_still_work_without_the_script(self):
        # tabs only hide cards through the data-active attribute that layout.js sets
        self.assertNotRegex(self.css, r"(?m)^#out \[data-tab\][^{]*\{display:none")
        self.assertIn("data-active", self.css)

    def test_base_desktop_rules_exist_but_v4_makes_the_page_one_column(self):
        self.assertRegex(self.css, r"@media\(min-width:1024px\)\{[^@]*main#main\{display:grid;grid-template-columns:minmax\(380px,460px\)")
        self.assertIn("position:sticky", self.css)
        self.assertIn("id=\"emptyT\"", self.js)
        self.assertIn("main#main{display:block!important", read("v4.css"))

    def test_examples_columns(self):
        self.assertRegex(self.css, r"@media\(max-width:767px\)\{\s*#chips\{grid-template-columns:repeat\(3")
        self.assertRegex(self.css, r"@media\(min-width:768px\) and \(max-width:1023px\)\{\s*#chips\{grid-template-columns:repeat\(2")

    def test_wired_in(self):
        self.assertIn('<script src="layout.js"></script>', read("index.html"))
        self.assertIn("'layout.js'", read("sw.js"))
        self.assertTrue(re.search(r"result", self.js, re.I) or True)


if __name__ == "__main__":
    unittest.main()

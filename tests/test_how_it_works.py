"""The How it works story: four steps, live numbers, truthful architecture wording, four languages."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(name):
    with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
        return f.read()


class TestHowItWorks(unittest.TestCase):
    def setUp(self):
        self.js = read("how.js")

    def test_section_exists_and_nav_link_points_to_it(self):
        self.assertIn('id="how"', read("how.html"))
        self.assertIn('<script src="how.js"></script>', read("how.html"))
        self.assertIn('href="how.html"', read("index.html"))
        self.assertNotIn('id="how"', read("index.html"))
        self.assertIn("how.html", read("nav.js"))
        self.assertIn("how.html", read("sw.js"))

    def test_four_steps_in_four_languages(self):
        for lang in ("en", "ms", "zh", "ta"):
            block = re.search(r"\n    %s: \{.*?\n      s: \[(.*?)\n      \]" % lang, self.js, re.S)
            self.assertTrue(block, lang)
            self.assertEqual(len(re.findall(r"\n        \['", block.group(1) + "\n")), 4, lang)

    def test_numbers_come_from_the_data_files(self):
        self.assertIn("data/laws.json", self.js)
        self.assertIn("trust.json", self.js)
        self.assertIn("IntersectionObserver", self.js)
        self.assertNotRegex(self.js, r"1,?976|\b174\b")

    def test_deadline_is_said_to_be_calculated_by_code(self):
        self.assertIn("calculated by code", self.js)
        self.assertIn("Example only", self.js)

    def test_processing_location_wording_is_truthful(self):
        self.assertIn("may be processed outside Malaysia", self.js)
        self.assertNotRegex(self.js.lower(), r"stays in malaysia|data never leaves")
        for part in ("CloudFront", "API Gateway", "Lambda", "Bedrock", "Claude Haiku 4.5", "Guardrails"):
            self.assertIn(part, self.js)

    def test_reduced_motion_shows_everything_at_once(self):
        self.assertIn("prefers-reduced-motion", self.js)


if __name__ == "__main__":
    unittest.main()

"""The README has the banner, badges, generated law table and diagrams; the GitHub setup notes exist."""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestReadme(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            self.text = f.read()

    def test_banner_badges_and_demo_link(self):
        for needle in ("docs/banner.svg", "badge.svg", "img.shields.io", "Live demo", "d19uik703m3ers.cloudfront.net"):
            self.assertIn(needle, self.text)

    def test_required_sections_in_order(self):
        names = ["What it does", "Demo", "Features", "Laws we cover", "How it works", "How verification works", "Evaluation results",
                 "Privacy and security", "Tech stack", "Repo structure", "Run the tests", "Deploy", "API", "Team", "Disclaimer"]
        last = -1
        for n in names:
            at = self.text.find("\n## " + n)
            self.assertGreater(at, last, n)
            last = at

    def test_two_mermaid_diagrams_and_the_maps(self):
        self.assertGreaterEqual(self.text.count("```mermaid"), 2)
        self.assertIn("flowchart", self.text)
        self.assertIn("sequenceDiagram", self.text)
        for m in ("law-map.svg", "tests-map.svg", "features-map.svg"):
            self.assertIn(m, self.text)
            self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", m)))

    def test_generated_blocks_and_files(self):
        for marker in ("<!-- LAWS:START -->", "<!-- LAWS:END -->", "<!-- EVAL:START -->"):
            self.assertIn(marker, self.text)
        for f in ("docs/banner.svg", "docs/social-preview.png", "docs/GITHUB_SETUP.md", "tools/screenshots.md"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, f)), f)
        for img in ("home-375", "home-1440", "laws-375", "laws-1440"):
            self.assertTrue(os.path.exists(os.path.join(ROOT, "docs", "screenshots", img + ".png")), img)

    def test_github_setup_lists_the_topics(self):
        with open(os.path.join(ROOT, "docs", "GITHUB_SETUP.md"), encoding="utf-8") as f:
            g = f.read()
        for t in ("aws", "amazon-bedrock", "legal-tech", "govtech", "malaysia", "serverless", "accessibility", "ai-safety"):
            self.assertIn("`%s`" % t, g)


if __name__ == "__main__":
    unittest.main()

"""Learn pages: only facts from backend/facts, each with its source, and up to date."""
import html
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_learn  # noqa: E402

ITEM = re.compile(r'<li data-fact="([A-Z]+-\d+)"><span lang="en">(.*?)</span><span class="src"><a href="(.*?)"')


class TestLearn(unittest.TestCase):
    def test_committed_pages_are_up_to_date(self):
        self.assertEqual(build_learn.main(["--check"]), 0)

    def test_every_listed_fact_exists_word_for_word_with_its_source(self):
        index = build_learn.factsload.load_index()
        files = build_learn.build()
        for area in build_learn.AREAS:
            page = files[f"learn/{area}.html"]
            items = ITEM.findall(page)
            self.assertTrue(items, area)
            self.assertEqual(len(items), page.count("data-fact="), area)
            for fact_id, text, url in items:
                self.assertEqual(html.unescape(text), index[fact_id]["text"], fact_id)
                self.assertEqual(html.unescape(url), index[fact_id]["source_url"], fact_id)
            wanted = {i for i, f in index.items() if f["file"][:-3] in build_learn.factpick.AREA_FILES[area]}
            self.assertEqual({i for i, _, _ in items}, wanted, area)
            self.assertIn(f'href="../?area={area}"', page)
            self.assertIn('<meta name="description"', page)

    def test_sitemap_lists_every_page(self):
        files = build_learn.build()
        for area in build_learn.AREAS:
            self.assertIn(f"{build_learn.SITE}/learn/{area}.html", files["sitemap.xml"])
        self.assertIn("sitemap.xml", files["robots.txt"])


if __name__ == "__main__":
    unittest.main()

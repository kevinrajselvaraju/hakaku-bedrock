"""laws.json is built from backend/facts and every topic belongs to one category."""
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import build_law_index  # noqa: E402
import factsload  # noqa: E402


class TestLawIndex(unittest.TestCase):
    def test_every_topic_file_has_a_category(self):
        with open(build_law_index.CATEGORIES, encoding="utf-8") as f:
            cats = json.load(f)
        topics = set(factsload.load_titles())
        self.assertEqual(topics - set(cats["topics"]), set(), "topic files without a category")
        self.assertEqual(set(cats["topics"]) - topics, set(), "categories for files that do not exist")
        self.assertEqual(set(cats["topics"].values()) - set(cats["categories"]), set())
        self.assertEqual(len(cats["categories"]), 10)

    def test_totals_match_the_fact_files(self):
        data = build_law_index.build()
        t = data["totals"]
        self.assertEqual(t["facts"], len(factsload.load_index()))
        self.assertEqual(t["topics"], len(data["topics"]))
        self.assertEqual(sum(t["facts"] for t in data["topics"]), t["facts"] if False else len(factsload.load_index()))
        self.assertEqual(sum(c["topics"] for c in data["categories"]), t["topics"])
        self.assertGreater(t["acts"], 50)
        self.assertRegex(t["last_verified"], r"^\d{4}-\d{2}-\d{2}$")
        for topic in data["topics"]:
            self.assertTrue(topic["acts"], topic["slug"])
            self.assertGreater(topic["facts"], 0)

    def test_committed_files_are_current(self):
        self.assertEqual(build_law_index.main(["--check"]), 0)


if __name__ == "__main__":
    unittest.main()


class TestLawPages(unittest.TestCase):
    def read(self, name):
        with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
            return f.read()

    def test_home_counters_come_from_laws_json_in_four_languages(self):
        page = self.read("index.html")
        self.assertIn("data/laws.json", page)
        self.assertEqual(page.count("lawsLine:"), 4)
        total = build_law_index.build()["totals"]
        for number in (total["facts"], total["topics"], total["acts"]):
            self.assertNotRegex(page, rf"(?<![\d.]){number}(?![\d.])\s+(?:verified|topics|Acts)", "number typed into the page")

    def test_laws_page_searches_filters_and_sorts_from_the_data(self):
        page = self.read("laws.html")
        for needle in ("data/laws.json", "normalize('NFD')", 'id="q"', 'id="sort"', 'id="cats"', "createElementNS", "?ask=", "learn_url"):
            self.assertIn(needle, page)
        self.assertIn("Kerja dan pekerjaan", page)

    def test_laws_page_is_cached_offline_and_linked(self):
        self.assertIn("'laws.html'", self.read("sw.js"))
        self.assertIn("'data/laws.json'", self.read("sw.js"))
        self.assertIn("laws.html", self.read("nav.js"))

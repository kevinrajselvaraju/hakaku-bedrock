"""Topic rules can live one batch per file in backend/rules/*.md, so new rules never conflict in app.py."""
import os
import re
import sys
import tempfile
import unittest
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import factpick  # noqa: E402

BACKEND = os.path.join(os.path.dirname(__file__), "..", "backend")
TODAY = date(2026, 12, 6)


class TestRuleLabels(unittest.TestCase):
    def test_old_and_named_labels_match(self):
        for line in ("10fk. Powers of attorney", "10c. For unfair", "10-powers-of-attorney. Powers", "10fk-attorney. x"):
            self.assertTrue(factpick._RULE.match(line), line)
        for line in ("11. Answer only", "1. Use ONLY", "Not a rule 10fk. x", "10-. x"):
            self.assertFalse(factpick._RULE.match(line), line)

    def test_named_rule_is_filtered_by_its_prefix(self):
        text = "10-attorney. Powers of attorney (PWA, Act 424): use only these.\n10-hill. Hill land (LNC, Act 385).\n11. Answer"
        kept = factpick.filter_rules(text, {"PWA"}, {"PWA", "LNC"})
        self.assertIn("10-attorney.", kept)
        self.assertNotIn("10-hill.", kept)
        self.assertIn("11. Answer", kept)


class TestRuleFiles(unittest.TestCase):
    def test_loader_reads_only_rule_lines_in_name_order(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "b.md"), "w", encoding="utf-8") as f:
                f.write("# notes\n10-two. Second rule.\n")
            with open(os.path.join(d, "a.md"), "w", encoding="utf-8") as f:
                f.write("10-one. First rule.   \nnot a rule\n")
            with open(os.path.join(d, "c.txt"), "w", encoding="utf-8") as f:
                f.write("10-skip. Ignored.\n")
            self.assertEqual(app.load_topic_rules(d), "10-one. First rule.\n10-two. Second rule.\n")
            self.assertEqual(app.load_topic_rules(os.path.join(d, "missing")), "")

    def test_rule_files_reach_the_prompt_before_rule_11(self):
        try:
            import app  # noqa: E402
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        p = app.system_prompt("en", TODAY)
        for line in app.TOPIC_RULES.splitlines():
            self.assertIn(line, p)
        if app.TOPIC_RULES:
            self.assertLess(p.index(app.TOPIC_RULES.splitlines()[0]), p.index("\n11. Answer only"))
        self.assertIn("\n11. Answer only by calling the give_answer tool.", p)

    def test_labels_are_unique_across_app_and_rule_files(self):
        labels = []
        with open(os.path.join(BACKEND, "app.py"), encoding="utf-8") as f:
            labels += re.findall(r"(?m)^(10[a-z]*(?:-[a-z0-9]+)*)\. ", f.read())
        folder = os.path.join(BACKEND, "rules")
        if os.path.isdir(folder):
            for name in sorted(os.listdir(folder)):
                if name.endswith(".md"):
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        labels += [m.group(1) for ln in f.read().splitlines() if (m := factpick.RULE_LINE.match(ln))]
        dupes = sorted({x for x in labels if labels.count(x) > 1})
        self.assertEqual(dupes, [], "duplicate rule labels")


if __name__ == "__main__":
    unittest.main()

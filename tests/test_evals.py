"""Every fact ID an eval case expects must exist in the verified facts."""
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
import factsload  # noqa: E402


class TestEvalCases(unittest.TestCase):
    def test_cases_cite_real_facts(self):
        with open(os.path.join(ROOT, "evals", "cases.yaml"), encoding="utf-8") as f:
            text = f.read()
        cited = [i.strip() for row in re.findall(r"must_cite: \[([^\]]*)\]", text) for i in row.split(",")]
        self.assertGreaterEqual(len(re.findall(r"- id: sh-", text)), 4)
        self.assertEqual(set(cited) - set(factsload.load_index()), set())

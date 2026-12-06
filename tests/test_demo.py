"""The offline demo needs one file per example chip and language."""
import json
import os
import unittest

DEMO = os.path.join(os.path.dirname(__file__), "..", "frontend", "demo")
AREAS = "work gig renting consumer police family housing land scam privacy harassment".split()
SHAPE = {"area", "issue_type", "event_date", "urgency", "rights", "rights_30s", "low_confidence", "sources",
         "triage", "action_plan", "agency", "documents", "law_refs", "letter", "whatsapp", "deadline",
         "today", "language", "disclaimer", "facts_checked", "checklist", "process_id", "issue_types", "deadlines", "evidence"}


class TestDemoFiles(unittest.TestCase):
    def test_every_example_has_a_placeholder_or_a_full_answer(self):
        for area in AREAS:
            for lang in ("en", "ms"):
                name = f"{area}.{lang}.json"
                with open(os.path.join(DEMO, name), encoding="utf-8") as f:
                    data = json.load(f)
                if "todo" not in data:
                    self.assertEqual(set(data), SHAPE, name)
                    self.assertEqual(data["language"], lang, name)

"""Office and process data: sourced, dated, well formed, and the same copy on the page as in the backend."""
import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

PHONE = re.compile(r"^(?:0\d{1,2}|603)[- ]?\d{2,4}[- ]?\d{3,4}$")
FIELDS = {"id", "agency", "name_en", "name_ms", "state", "address", "phone", "website", "online_filing_url",
          "hours", "source_url", "verified_on"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load(folder, name):
    with open(os.path.join(ROOT, folder, "data", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


class TestPlaces(unittest.TestCase):
    def test_offices_are_sourced_and_dated(self):
        offices = load("backend", "agencies")
        for o in offices:
            self.assertEqual(set(o), FIELDS, o["id"])
            self.assertTrue(o["source_url"].startswith("https://"), o["id"])
            self.assertRegex(o["verified_on"], DATE)
        self.assertEqual(len({o["id"] for o in offices}), len(offices))

    def test_phone_numbers_have_an_allowed_format(self):
        for o in load("backend", "agencies"):
            if o["phone"]:
                self.assertRegex(o["phone"], PHONE, o["id"])

    def test_every_stage_has_a_source(self):
        agencies = {o["agency"] for o in load("backend", "agencies")} | {""}
        for p in load("backend", "processes"):
            self.assertIn(p["agency"], agencies, p["id"])
            for s in p["stages"]:
                self.assertTrue(s["name_en"] and s["name_ms"], p["id"])
                self.assertTrue(s["source_url"].startswith("https://"), p["id"])
                self.assertEqual(len(s["what_to_bring"]["en"]), len(s["what_to_bring"]["ms"]), p["id"])

    def test_page_copy_matches_backend(self):
        for name in ("agencies", "processes"):
            self.assertEqual(load("frontend", name), load("backend", name), name)

    def test_process_ids_exist(self):
        try:
            import app
        except ImportError:
            self.skipTest("boto3 not installed")
        ids = {p["id"] for p in load("backend", "processes")}
        self.assertEqual(set(app.PROCESS_BY_ISSUE.values()) | {app.process_id("privacy", "other")}, ids)
        self.assertEqual(app.process_id("other", "other"), "")

    def test_johor_dismissal_has_an_office_with_a_source(self):
        found = [o for o in load("backend", "agencies") if o["agency"] == "jppm" and o["state"] == "Johor"]
        self.assertTrue(found and all(o["address"] and o["source_url"] for o in found))


if __name__ == "__main__":
    unittest.main()

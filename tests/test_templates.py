import json
import os
import re
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import letters as L  # noqa: E402

try:
    import app
except ModuleNotFoundError:  # boto3 not installed
    app = None

NAMES = ["unpaid_wages", "dismissal_reasons", "deposit_refund", "consumer_refund",
         "pdpa_access", "legal_aid", "complaint_cover"]
ALLOWED = {"[NAME]", "[IC NUMBER]", "[ADDRESS]", "[DATE]", "[OTHER PARTY]"}


class TestTemplates(unittest.TestCase):
    def test_each_template_exists_in_both_languages_with_the_same_placeholders(self):
        for name in NAMES:
            found = {lang: set(re.findall(r"\[[^\]]+\]", L.load(name, lang))) for lang in ("en", "ms")}
            self.assertEqual(found["en"], found["ms"], name)
            self.assertTrue(ALLOWED <= found["en"] or name in ("complaint_cover",) or ALLOWED - {"[IC NUMBER]"} <= found["en"], name)
            self.assertNotIn("(", L.load(name, "en").replace("(Jabatan", ""), name)

    def test_templates_state_no_sections_limits_or_amounts(self):
        for name in NAMES:
            for lang in ("en", "ms"):
                text = re.sub(r"\[[^\]]+\]", "", L.load(name, lang)).replace("Act 2010", "").replace("Peribadi 2010", "")
                self.assertNotRegex(text, r"\d|\bs\.|\b[Ss]ection\b|\bSeksyen\b|RM", f"{name}.{lang}")

    def test_pick(self):
        cases = [("work", "I was fired and not paid my salary", "unpaid_wages"),
                 ("work", "I was dismissed yesterday", "dismissal_reasons"),
                 ("renting", "My landlord kept my deposit", "deposit_refund"),
                 ("renting", "My landlord changed the locks", "complaint_cover"),
                 ("consumer", "The phone is broken", "consumer_refund"),
                 ("privacy", "A company leaked my data", "pdpa_access"),
                 ("police", "My brother was arrested", "legal_aid"),
                 ("unsure", "Saya dipecat semalam", "dismissal_reasons"),
                 ("scam", "Money was taken from my account", "complaint_cover")]
        for area, text, want in cases:
            self.assertEqual(L.pick(area, text), want, text)

    @unittest.skipIf(app is None, "boto3 not installed")
    def test_handler_sends_the_matching_template(self):
        seen = {}

        def fake(system, user, retry_until=None):
            seen["system"] = system
            raise RuntimeError("stop here")

        body = {"situation": "My landlord kept my deposit", "area": "renting", "language": "ms"}
        with mock.patch.object(app, "analyse", fake), mock.patch.object(app, "pick_files", return_value=["tenancy"]):
            app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(body)})
        self.assertIn(L.load("deposit_refund", "ms"), seen["system"])


if __name__ == "__main__":
    unittest.main()

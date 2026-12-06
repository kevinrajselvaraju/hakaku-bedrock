"""Citations point at the exact section, qualifiers stay, duplicates merge, dates are readable, regions are separate."""
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import unittest

from support import ask, model_answer

ROOT = os.path.join(os.path.dirname(__file__), "..")
FIRED = "I was fired and my employer has not paid my last salary. [Location: Peninsular]"


class TestFactSplit(unittest.TestCase):
    def setUp(self):
        try:
            import factsload
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        self.index = factsload.load_index()

    def test_each_wage_section_is_its_own_fact(self):
        sections = {i: self.index[i]["section"] for i in ("EMP-20", "EMP-30", "EMP-31")}
        self.assertEqual(sections, {"EMP-20": "s.19(1)", "EMP-30": "s.19(2)", "EMP-31": "s.20"})

    def test_section_20_keeps_its_normal_termination_qualifier(self):
        text = self.index["EMP-31"]["text"]
        self.assertIn("normal termination", text)
        self.assertIn("s.11(1) or s.12", text)
        self.assertEqual(self.index["EMP-31"]["source_url"], self.index["EMP-20"]["source_url"])
        self.assertEqual(self.index["EMP-31"]["verified_on"], self.index["EMP-20"]["verified_on"])

    def test_s19_1_no_longer_carries_the_s20_rule(self):
        self.assertNotIn("contract ends", self.index["EMP-20"]["text"])


class TestAnswers(unittest.TestCase):
    def setUp(self):
        try:
            import app  # noqa: F401
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")

    def test_parent_and_child_sections_show_once_the_specific_one(self):
        r = ask(FIRED, model_answer(rights=[{"text": "You can complain to the Labour Department.", "fact_ids": ["EMP-26", "EMP-1"]}]),
                exact_date="2026-11-16")
        ids = r["rights"][0]["fact_ids"]
        self.assertEqual(ids, ["EMP-1"])
        self.assertEqual([x["title"] for x in r["sources"]], ["Employment Act 1955 s.69(1)"])

    def test_an_exact_repeat_is_shown_once(self):
        import app
        self.assertEqual(app.specific_ids(["EMP-1", "EMP-1"]), ["EMP-1"])
        self.assertEqual(app.specific_ids(["EMP-20", "EMP-31"]), ["EMP-20", "EMP-31"])  # different sections stay

    def test_iso_dates_become_readable_in_letter_and_whatsapp(self):
        bad = model_answer(letter="I was dismissed on 2026-11-16. Reply by 2026-12-13.",
                           whatsapp="HAK AKU: Your last day to file is 2027-01-15 and your employer must reply.")
        r = ask(FIRED, bad, exact_date="2026-11-16")
        text = r["letter"] + r["whatsapp"]
        self.assertNotRegex(text, r"\d{4}-\d{2}-\d{2}")
        self.assertIn("16 Nov 2026", r["letter"])
        self.assertIn("13 Dec 2026", r["letter"])

    def test_malay_uses_malay_month_names(self):
        import deadlines
        self.assertEqual(deadlines.fmt(dt.date(2027, 3, 5), "ms"), "5 Mac 2027")
        self.assertEqual(deadlines.fmt(dt.date(2027, 3, 5), "en"), "5 Mar 2027")
        self.assertEqual(deadlines.humanize("pada 2026-12-25", "ms"), "pada 25 Dis 2026")
        self.assertEqual(deadlines.humanize("order 2026-13-45 stays", "en"), "order 2026-13-45 stays")

    def test_no_time_limit_is_said_one_way(self):
        r = ask(FIRED, model_answer(rights=[{"text": "You can complain to the Labour Department about unpaid wages without any time limit being verified.",
                                             "fact_ids": ["EMP-1"]}]), exact_date="2026-11-16")
        t = r["rights"][0]["text"]
        self.assertNotIn("being verified", t)
        self.assertTrue(t.endswith("Our verified facts state no time limit for this."), t)

    def test_each_region_sees_only_its_own_wage_line(self):
        import deadlines
        today = dt.date(2026, 12, 6)
        pen = deadlines.compute_deadline("wage_claim", None, today, "en", None, "Peninsular")["headline"]
        sar = deadlines.compute_deadline("wage_claim", None, today, "en", None, "Sarawak")["headline"]
        sab = deadlines.compute_deadline("wage_claim", None, today, "en", None, "Sabah")["headline"]
        self.assertTrue(pen.startswith("Peninsular Malaysia:") and "Sarawak" not in pen and "Sabah" not in pen, pen)
        self.assertTrue(sar.startswith("Sarawak:") and "Peninsular" not in sar and "Sabah" not in sar, sar)
        self.assertTrue(sab.startswith("Sabah:") and "Sarawak" not in sab, sab)
        for lang in ("ms", "zh", "ta"):
            self.assertNotEqual(deadlines.TEXT[lang]["wage_rule_peninsular"], deadlines.TEXT[lang]["wage_rule_sarawak"])

    def test_prompt_keeps_scope_and_gives_the_exact_no_limit_sentence(self):
        import app
        for lang, phrase in (("en", "Our verified facts state no time limit for this."),
                             ("ms", "Fakta disahkan kami tidak menyatakan had masa untuk ini.")):
            p = app.system_prompt(lang, dt.date(2026, 12, 6), [])
            self.assertIn(phrase, p)
            self.assertIn("never state a qualified rule as if it covered every case", p)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestPageDates(unittest.TestCase):
    def test_page_formats_the_checked_date_and_never_shows_iso(self):
        html = open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8").read()
        m = re.search(r"var MON=.*?\n(?=// Other deadlines)", html, re.S)
        self.assertTrue(m)
        script = m.group(0) + "console.log(JSON.stringify([fmtIso('2026-12-05','en'),fmtIso('2026-12-05','ms'),fmtIso('2026-12-05','zh'),fmtIso('2026-12-05','ta')]))"
        out = subprocess.run(["node", "-e", script], capture_output=True, text=True, encoding="utf-8", timeout=30, check=True).stdout
        self.assertEqual(json.loads(out), ["5 Dec 2026", "5 Dis 2026", "2026" + chr(0x5e74) + "12" + chr(0x6708) + "5" + chr(0x65e5), "5 Dec 2026"])
        self.assertIn("fmtIso(src.verified_on,cur)", html)
        self.assertIn("fmtIso(d.facts_checked,cur)", html)
        self.assertIn("fmtIso(o.verified_on,cur)", html)


if __name__ == "__main__":
    unittest.main()

"""Result first, adaptive Step 2, a one-row mobile header, one Read aloud."""
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))


def page():
    with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
        return f.read()


class TestResultFirst(unittest.TestCase):
    def setUp(self):
        self.html = page()

    def test_result_hides_examples_learn_grid_and_intro(self):
        self.assertIn("function examples(show){$('examples').hidden=!show;document.body.classList.toggle('has-result',!show)}", self.html)
        rule = re.search(r"body\.has-result[^{]*\{display:none\}", self.html).group(0)
        for part in ("#examples", ".learn", ".hero h1", ".badges"):
            self.assertIn(part, rule)

    def test_focus_moves_to_the_deadline_heading(self):
        self.assertIn('id="dlT" tabindex="-1"', self.html)
        self.assertIn("showResult(nc)", self.html)
        self.assertIn("hd.focus({preventScroll:true})", self.html)
        self.assertIn("requestAnimationFrame(function(){requestAnimationFrame(function(){hd.scrollIntoView", self.html)

    def test_start_a_new_case_label(self):
        self.assertIn("restart:'Start a new case'", self.html)
        self.assertNotIn("Start over", self.html)

    def test_reply_language_is_collapsed(self):
        self.assertRegex(self.html, r'<details class="q" id="qLang"><summary[^>]*data-i="chgLang"')
        self.assertEqual(len(re.findall(r"[,{]chgLang:'", self.html)), 4)

    def test_step_two_questions_are_per_area(self):
        self.assertIn("var NEEDS={qLoc:['work','land'],qNotice:['work'],qAmount:['consumer','renting']}", self.html)

    def test_not_sure_location_is_sent_so_it_is_not_asked_again(self):
        self.assertIn("pre+='[Location: '+(form.loc||'Not sure')+'] '", self.html)
        import intake
        self.assertEqual(intake.needs("work", "[Location: Not sure] My boss did not pay me.", None, "en"), [])
        self.assertEqual([q["key"] for q in intake.needs("work", "My boss did not pay me.", None, "en")], ["location"])

    def test_grids_are_four_columns_on_desktop_and_three_on_mobile(self):
        self.assertIn(".chips{display:grid;grid-template-columns:repeat(4,1fr)", self.html)
        self.assertIn("@media(max-width:560px){.chips{grid-template-columns:repeat(3,1fr)}}", self.html)

    def test_mobile_header_is_one_row(self):
        self.assertIn('<select id="uiLangSel" class="langsel"', self.html)
        self.assertIn("@media(max-width:899px){header .wrap{flex-wrap:nowrap}.tools{width:auto}}", self.html)
        self.assertIn("@media(max-width:560px){.toggle{display:none}.langsel{display:block", self.html)
        self.assertIn("@media(max-width:359px){.brand small{display:none}}", self.html)

    def test_harassment_is_in_the_learn_grid_and_has_a_page(self):
        self.assertIn("'privacy', 'harassment']", self.html)
        with open(os.path.join(ROOT, "frontend", "learn", "harassment.html"), encoding="utf-8") as f:
            learn = f.read()
        self.assertIn("data-fact=", learn)
        self.assertIn("Online Safety Act", learn)

    def test_one_read_aloud_for_the_whole_answer(self):
        self.assertIn('id="actbar"', self.html)
        self.assertIn("rb.id='readAll'", self.html)
        self.assertNotIn("querySelectorAll('#out .card:not(#fb):not(.noread)').forEach", self.html)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestWhenChip(unittest.TestCase):
    def pick(self, days_ago):
        m = re.search(r"function whenFor\(iso\).*?\n(?=function syncWhen)", page(), re.S)
        self.assertTrue(m)
        day = (dt.date.today() - dt.timedelta(days=days_ago)).isoformat()
        out = subprocess.run(["node", "-e", m.group(0) + "console.log(whenFor('%s'))" % day],
                             capture_output=True, text=True, encoding="utf-8", timeout=30, check=True).stdout
        return out.strip()

    def test_exact_date_picks_the_matching_chip(self):
        self.assertEqual(self.pick(0), "today")
        self.assertEqual(self.pick(3), "this_week")
        self.assertEqual(self.pick(20), "this_month")
        self.assertEqual(self.pick(120), "longer_ago")


if __name__ == "__main__":
    unittest.main()

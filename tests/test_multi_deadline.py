"""One story can hold two issues; the most urgent deadline is the one shown first."""
import unittest

from support import ask, model_answer

FIRED = "I was fired and my employer has not paid my last salary. [Location: Peninsular]"


class TestMultiDeadline(unittest.TestCase):
    def setUp(self):
        try:
            import app  # noqa: F401
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")

    def test_dismissal_beats_wages_when_the_model_lists_both(self):
        r = ask(FIRED, model_answer(issue_types=["wage_claim", "unfair_dismissal"]), exact_date="2026-11-16")
        self.assertEqual(r["deadline"]["last_day"], "2027-01-15")
        self.assertEqual(r["deadline"]["issue"], "unfair_dismissal")
        self.assertEqual({d["issue"] for d in r["deadlines"]}, {"wage_claim", "unfair_dismissal"})
        self.assertEqual(r["deadlines"][0]["issue"], "unfair_dismissal")
        wages = [d for d in r["deadlines"] if d["issue"] == "wage_claim"][0]
        self.assertEqual(wages["short"], "no time limit stated in our verified facts")  # the chip text under the ring

    def test_code_adds_dismissal_when_the_model_leaves_it_out(self):
        r = ask(FIRED, model_answer(issue_types=["wage_claim"]), exact_date="2026-11-16")
        self.assertEqual(r["deadline"]["last_day"], "2027-01-15")
        self.assertIn("unfair_dismissal", r["issue_types"])
        self.assertEqual(r["issue_type"], "wage_claim")  # the primary issue is unchanged

    def test_code_adds_dismissal_when_the_area_came_back_unsure(self):
        r = ask("My boss sacked me last week and also kept my deposit. [Location: Peninsular]", model_answer(area="unsure", issue_type="other", issue_types=["other"]), exact_date="2026-11-16")
        self.assertIn("unfair_dismissal", r["issue_types"])
        self.assertEqual(r["deadline"]["last_day"], "2027-01-15")
        self.assertEqual(r["issue_type"], "unfair_dismissal")  # the main issue, so checklist and process match
        self.assertEqual(r["area"], "work")

    def test_main_issue_is_not_left_as_other_when_the_model_listed_real_issues(self):
        r = ask("I was sacked last week and my landlord is also refusing to return my deposit. [Location: Peninsular]",
                model_answer(area="other", issue_type="other", issue_types=["unfair_dismissal", "deposit"]), exact_date="2026-11-16")
        self.assertEqual(r["issue_type"], "unfair_dismissal")
        self.assertEqual(r["process_id"], "unfair_dismissal")


    def test_unsure_story_without_dismissal_words_gets_no_dismissal(self):
        r = ask("My landlord kept my deposit. [Location: Peninsular]", model_answer(area="unsure", issue_type="other", issue_types=["other"]))
        self.assertNotIn("unfair_dismissal", r["issue_types"])

    def test_late_salary_stays_wage_only(self):
        r = ask("My salary is two weeks late and I want to know my options. [Location: Peninsular]", exact_date="2026-11-16")
        self.assertEqual(r["issue_types"], ["wage_claim"])
        self.assertEqual([d["issue"] for d in r["deadlines"]], ["wage_claim"])
        self.assertEqual(r["deadline"]["kind"], "rule")

    def test_moneylender_answer_gets_no_bank_scam_card(self):
        rights = [{"text": "An unlicensed lender cannot enforce the loan.", "fact_ids": ["MON-2"]}]
        r = ask("An Ah Long is threatening my family.", model_answer(area="scam", issue_type="other", issue_types=["other"], rights=rights))
        self.assertEqual(r["deadline"]["kind"], "none")

    def test_dismissal_words_in_four_languages(self):
        import intake
        for text in ("I was sacked yesterday", "Saya dipecat semalam", "我被解雇了", "நான் பணிநீக்கம் செய்யப்பட்டேன்", "they let me go last week", "My boss terminated me yesterday"):
            self.assertTrue(intake.dismissed(text), text)
        for text in ("my salary is two weeks late", "I resigned and want my leave pay",
                     "My internet provider terminated my subscription", "The security guard would not let me go"):
            self.assertFalse(intake.dismissed(text), text)

    def test_most_urgent_order(self):
        import deadlines
        dated = {"kind": "date", "status": "open", "days_left": 40}
        sooner = {"kind": "date", "status": "open", "days_left": 5}
        urgent = {"kind": "rule", "status": "urgent"}
        info = {"kind": "rule", "status": "info"}
        passed = {"kind": "date", "status": "passed", "days_left": -3}
        got = sorted([info, passed, urgent, dated, sooner], key=deadlines.urgency)
        self.assertEqual(got, [sooner, dated, urgent, passed, info])

    def test_recorded_work_demo_shows_the_sixty_day_countdown(self):
        import json
        import os
        for lang in ("en", "ms"):
            path = os.path.join(os.path.dirname(__file__), "..", "frontend", "demo", "work.%s.json" % lang)
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            self.assertEqual(d["deadline"]["last_day"], "2027-01-15", lang)
            self.assertEqual({x["issue"] for x in d["deadlines"]}, {"wage_claim", "unfair_dismissal"}, lang)


if __name__ == "__main__":
    unittest.main()

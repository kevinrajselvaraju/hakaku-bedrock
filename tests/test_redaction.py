"""Personal details are hidden from typed text and from the words read out of a file. Pattern matching, not a guarantee."""
import os
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "evals"))
import mask  # noqa: E402
import run  # noqa: E402


class TestRedaction(unittest.TestCase):
    def test_personal_details_are_hidden(self):
        for text, secrets in (
            ("Name: Tan Wei Ming\nAddress: 12 Lorong Damai, Kuala Lumpur", ("Tan Wei", "Damai")),
            ("I am Ahmad Faiz bin Abdullah.", ("Ahmad", "Abdullah")),
            ("MUTHU A/L RAMAN resigned", ("MUTHU", "RAMAN")),
            ("Mr Lee Chong sacked me", ("Lee", "Chong")),
            ("No. 12, Jalan Merdeka 3, 43000 Kajang, Selangor", ("Merdeka", "43000")),
            ("IC 900101\u201301\u20131234, passport A12345678", ("900101", "A12345678")),
            ("card 4111 1111 1111 1111, call +65 9123 4567 or 012.345.6789", ("1111", "9123", "6789")),
        ):
            out = mask.mask(text)
            for secret in secrets:
                self.assertNotIn(secret, out, text)

    def test_ordinary_wording_and_places_survive(self):
        for text in ("Tuan Rumah saya enggan pulangkan deposit", "I threw it in the bin today",
                     "I work at Jalan Ampang since 2019", "Paid RM1,300.50 on 2026-11-15, s.20(1A), 60 days"):
            self.assertEqual(mask.mask(text), text)
        self.assertIn("Kuching, Sarawak", mask.mask("No. 3, Lorong 5, 93000 Kuching, Sarawak"))

    def test_the_eval_situations_are_not_changed(self):
        for case in run.load_cases():
            self.assertEqual(mask.mask(case["situation"]), case["situation"], case["id"])

    def test_hostile_input_stays_fast(self):
        t0 = time.time()
        for piece in ("Ab ", "Jalan ", "Name: ", "Mr ", "No. 1, ", "+1 ", "1 "):
            mask.mask((piece * 20000)[:20000])
        self.assertLess(time.time() - t0, 10)


if __name__ == "__main__":
    unittest.main()

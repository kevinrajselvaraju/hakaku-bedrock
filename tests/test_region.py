"""Unpaid-wage deadline text follows the region the user named."""
import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend"))

import deadlines as D  # noqa: E402
import intake as I  # noqa: E402

TODAY = dt.date(2026, 12, 5)


class TestRegion(unittest.TestCase):
    def test_region_from_form_or_text(self):
        self.assertEqual(I.region("[Location: Sabah] my pay is late"), "Sabah")
        self.assertEqual(I.region("I work in Selangor"), "Peninsular")
        self.assertEqual(I.region("I work in Kuching"), "Sarawak")
        self.assertEqual(I.region("[Location: Peninsular] I used to work in Sabah"), "Peninsular")

    def test_unknown_or_mixed_is_empty(self):
        self.assertEqual(I.region("my boss did not pay me"), "")
        self.assertEqual(I.region("I worked in Sabah and in Johor"), "")

    def test_wage_card_shows_only_the_users_region(self):
        for lang in ("en", "ms", "zh", "ta"):
            full = D.compute_deadline("wage_claim", None, TODAY, lang)["headline"]
            sabah = D.compute_deadline("wage_claim", None, TODAY, lang, region="Sabah")["headline"]
            other = D.compute_deadline("wage_claim", None, TODAY, lang, region="Peninsular")["headline"]
            self.assertIn(sabah, full)
            self.assertIn(other, full)
            self.assertNotEqual(sabah, other)
            sarawak = D.compute_deadline("wage_claim", None, TODAY, lang, region="Sarawak")["headline"]
            self.assertIn(sarawak, full)
            self.assertNotEqual(sarawak, other)
            self.assertIn("s.129B", sabah)
            self.assertNotIn("s.129B", other)


if __name__ == "__main__":
    unittest.main()

import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import deadlines as D  # noqa: E402

TODAY = dt.date(2026, 12, 5)


class TestDeadlines(unittest.TestCase):
    def test_dismissal_open(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 11, 20), TODAY)
        self.assertEqual(r["last_day"], "2027-01-19")
        self.assertEqual(r["days_left"], 45)
        self.assertEqual(r["status"], "open")

    def test_dismissal_passed(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 10, 4), TODAY)
        self.assertEqual(r["last_day"], "2026-12-03")
        self.assertEqual(r["status"], "passed")
        self.assertIn("Legal Aid", r["headline"])

    def test_dismissal_last_day_today(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 10, 6), TODAY)
        self.assertEqual(r["days_left"], 0)
        self.assertEqual(r["status"], "today")

    def test_dismissal_needs_date(self):
        self.assertEqual(D.compute_deadline("unfair_dismissal", None, TODAY)["kind"], "need_date")

    def test_consumer_three_years_and_leap_day(self):
        r = D.compute_deadline("consumer_claim", dt.date(2024, 2, 29), TODAY)
        self.assertEqual(r["last_day"], "2027-02-28")

    def test_police_is_urgent_rule(self):
        self.assertEqual(D.compute_deadline("arrest", None, TODAY)["status"], "urgent")

    def test_gig_never_invents_filing_deadline(self):
        r = D.compute_deadline("gig_deactivation", dt.date(2026, 11, 1), TODAY)
        self.assertEqual(r["kind"], "rule")
        self.assertNotIn("last_day", r)

    def test_unknown_issue_has_no_deadline(self):
        self.assertEqual(D.compute_deadline("deposit", dt.date(2026, 11, 1), TODAY)["kind"], "none")

    def test_malay_text(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 10, 4), TODAY, "ms")
        self.assertIn("Bantuan Guaman", r["headline"])

    def test_parse_date_rejects_future_and_garbage(self):
        self.assertIsNone(D.parse_date("2027-01-01", TODAY))
        self.assertIsNone(D.parse_date("not a date", TODAY))
        self.assertIsNone(D.parse_date("1999-01-01", TODAY))
        self.assertEqual(D.parse_date("2026-10-04", TODAY), dt.date(2026, 10, 4))

    def test_today_myt_rolls_over_at_utc_plus_8(self):
        late_utc = dt.datetime(2026, 12, 4, 17, 0, tzinfo=dt.timezone.utc)  # 01:00 on 5 Dec in Malaysia
        self.assertEqual(D.today_myt(late_utc), dt.date(2026, 12, 5))

class TestNoticePeriod(unittest.TestCase):
    def test_dismissed_with_notice_counts_from_notice_end(self):
        # dismissed 1 Nov, notice ends 30 Nov -> 60 days after 30 Nov = 29 Jan 2027
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 11, 1), TODAY, "en", dt.date(2026, 11, 30))
        self.assertEqual(r["last_day"], "2027-01-29")
        self.assertIn("notice", r["rule"].lower())

    def test_notice_end_before_dismissal_is_ignored(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 11, 20), TODAY, "en", dt.date(2026, 11, 1))
        self.assertEqual(r["last_day"], "2027-01-19")

    def test_notice_end_ignored_for_other_issues(self):
        r = D.compute_deadline("consumer_claim", dt.date(2026, 1, 1), TODAY, "en", dt.date(2026, 11, 30))
        self.assertEqual(r["last_day"], "2029-01-01")

    def test_parse_notice_end_allows_near_future(self):
        self.assertEqual(D.parse_notice_end("2026-12-20", TODAY), dt.date(2026, 12, 20))
        self.assertIsNone(D.parse_notice_end("2030-01-01", TODAY))
        self.assertIsNone(D.parse_notice_end("garbage", TODAY))

    def test_malay_notice_rule(self):
        r = D.compute_deadline("unfair_dismissal", dt.date(2026, 11, 1), TODAY, "ms", dt.date(2026, 11, 30))
        self.assertIn("notis", r["rule"])


if __name__ == "__main__":
    unittest.main()

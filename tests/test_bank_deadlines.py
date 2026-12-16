"""Case bank: deadlines are plain calendar arithmetic (backend/deadlines.py), in all four languages.

Every expected date below is written out as a literal and was checked by hand against the calendar, so these
rows do not simply repeat the code's own sum. "Today" is fixed at 6 December 2026 unless a row says otherwise.
Rule figures are also checked against the verified facts in backend/facts, because CLAUDE.md says the two must agree.
"""
import datetime as dt
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
import deadlines as d  # noqa: E402
import factsload  # noqa: E402

D = dt.date
TODAY = D(2026, 12, 6)
LANGS = ("en", "ms", "zh", "ta")

# Unfair dismissal: 60 days from the dismissal (IR Act s.20(1A), fact EMP-28).
# (id, today, dismissed on, notice ends on, last day, status, days left)
DISMISSAL = [
    ("dismissed-today", TODAY, D(2026, 12, 6), None, D(2027, 2, 4), "open", 60),
    ("dismissed-yesterday", TODAY, D(2026, 12, 5), None, D(2027, 2, 3), "open", 59),
    ("one-day-left", TODAY, D(2026, 10, 8), None, D(2026, 12, 7), "open", 1),
    ("last-day-is-today", TODAY, D(2026, 10, 7), None, D(2026, 12, 6), "today", 0),
    ("missed-by-one-day", TODAY, D(2026, 10, 6), None, D(2026, 12, 5), "passed", -1),
    ("missed-by-months", TODAY, D(2026, 1, 15), None, D(2026, 3, 16), "passed", -265),
    ("year-end-crossing", TODAY, D(2026, 11, 2), None, D(2027, 1, 1), "open", 26),
    ("leap-day-lands-on-29-feb", D(2028, 1, 2), D(2027, 12, 31), None, D(2028, 2, 29), "open", 58),
    ("leap-year-window-ends-today", D(2028, 3, 1), D(2028, 1, 1), None, D(2028, 3, 1), "today", 0),
    ("non-leap-feb", D(2027, 2, 20), D(2027, 1, 1), None, D(2027, 3, 2), "open", 10),
    ("ten-days-ago", TODAY, D(2026, 11, 26), None, D(2027, 1, 25), "open", 50),
    ("a-year-ago", TODAY, D(2025, 12, 6), None, D(2026, 2, 4), "passed", -305),
    ("notice-still-running", TODAY, D(2026, 11, 20), D(2026, 12, 20), D(2027, 2, 18), "open", 74),
    ("notice-ended-today", TODAY, D(2026, 10, 1), D(2026, 12, 6), D(2027, 2, 4), "open", 60),
    ("notice-ended-long-ago", TODAY, D(2026, 8, 1), D(2026, 9, 30), D(2026, 11, 29), "passed", -7),
    ("notice-before-dismissal-is-ignored", TODAY, D(2026, 11, 30), D(2026, 11, 1), D(2027, 1, 29), "open", 54),
    ("notice-equals-dismissal", TODAY, D(2026, 12, 1), D(2026, 12, 1), D(2027, 1, 30), "open", 55),
    ("notice-next-year", TODAY, D(2026, 12, 1), D(2027, 6, 1), D(2027, 7, 31), "open", 237),
]

# Consumer claim at the Tribunal: three years (CON-3).
CONSUMER = [
    ("bought-today", TODAY, D(2026, 12, 6), D(2029, 12, 6), "open", 1096),
    ("exactly-three-years", TODAY, D(2023, 12, 6), D(2026, 12, 6), "today", 0),
    ("one-day-late", TODAY, D(2023, 12, 5), D(2026, 12, 5), "passed", -1),
    ("one-day-left", TODAY, D(2023, 12, 7), D(2026, 12, 7), "open", 1),
    ("leap-day-purchase", D(2027, 2, 1), D(2024, 2, 29), D(2027, 2, 28), "open", 27),
    ("leap-to-leap", D(2023, 2, 28), D(2020, 2, 29), D(2023, 2, 28), "today", 0),
    ("long-ago", TODAY, D(2019, 5, 20), D(2022, 5, 20), "passed", -1661),
    ("last-month", TODAY, D(2026, 11, 6), D(2029, 11, 6), "open", 1066),
]

# Rules with no date to count from. (issue, status, figures that must appear in all four languages)
RULES = [
    ("arrest", "urgent", ("24", "117")),
    ("domestic_violence", "urgent", ("2", "7", "999")),
    ("scam", "urgent", ("997", "24", "6")),
    ("homebuyer_claim", "info", ("12",)),
    ("privacy_request", "info", ("21", "14")),
    ("gig_deactivation", "info", ("60", "30")),
    ("gig_dispute", "info", ("60", "30")),
    ("land_ncr", "info", ("60", "21")),
    ("wage_claim", "info", ()),
    ("other", "info", ()),
    ("deposit", "info", ()),
    ("totally_unknown_issue", "info", ()),
]

# Unpaid wages depend on the place (SBH-2 for Sabah; no limit is stated in the facts for the rest).
WAGE_BY_REGION = [
    ("Sabah", "wage_rule_sabah", True),
    ("Sarawak", "wage_rule_sarawak", False),
    ("Peninsular", "wage_rule_peninsular", False),
    ("", "wage_rule", False),
    ("Kelantan", "wage_rule", False),  # only the three known names count
]


class TestDismissal(unittest.TestCase):
    def test_every_row_in_every_language(self):
        for cid, today, event, notice, last, status, left in DISMISSAL:
            for lang in LANGS:
                with self.subTest(f"{cid}/{lang}"):
                    r = d.compute_deadline("unfair_dismissal", event, today, lang, notice)
                    self.assertEqual((r["kind"], r["status"]), ("date", status))
                    self.assertEqual(r["last_day"], last.isoformat())
                    self.assertEqual(r["days_left"], left)
                    self.assertEqual(r["last_day_label"], d.fmt(last, lang))
                    if status == "open":
                        self.assertIn(d.fmt(last, lang), r["headline"])
                        self.assertIn(str(left), r["headline"])
                    else:  # a passed or last-day headline carries no date
                        self.assertEqual(r["headline"], d.TEXT[lang][status])
                    self.assertEqual(r["rule"], d.TEXT[lang]["dismissal_notice_rule" if notice and notice >= event else "dismissal_rule"])

    def test_without_a_date_it_asks_for_one(self):
        for lang in LANGS:
            with self.subTest(lang):
                r = d.compute_deadline("unfair_dismissal", None, TODAY, lang)
                self.assertEqual((r["kind"], r["status"]), ("need_date", "unknown"))
                self.assertNotIn("last_day", r)
                self.assertIn("60", r["headline"])

    def test_a_notice_end_without_a_dismissal_date_still_asks_for_a_date(self):
        self.assertEqual(d.compute_deadline("unfair_dismissal", None, TODAY, "en", D(2026, 12, 20))["kind"], "need_date")


class TestConsumer(unittest.TestCase):
    def test_every_row_in_every_language(self):
        for cid, today, event, last, status, left in CONSUMER:
            for lang in LANGS:
                with self.subTest(f"{cid}/{lang}"):
                    r = d.compute_deadline("consumer_claim", event, today, lang)
                    self.assertEqual((r["kind"], r["status"], r["last_day"], r["days_left"]),
                                     ("date", status, last.isoformat(), left))

    def test_no_purchase_date_gives_the_rule_only(self):
        for lang in LANGS:
            with self.subTest(lang):
                r = d.compute_deadline("consumer_claim", None, TODAY, lang)
                self.assertEqual((r["kind"], r["status"]), ("rule", "unknown"))
                self.assertIn("3", r["rule"])


class TestRulesWithoutADate(unittest.TestCase):
    def test_status_and_figures_in_every_language(self):
        for issue, status, figures in RULES:
            for lang in LANGS:
                with self.subTest(f"{issue}/{lang}"):
                    r = d.compute_deadline(issue, D(2026, 11, 1), TODAY, lang)
                    self.assertEqual(r["status"], status)
                    self.assertNotIn("last_day", r)
                    for figure in figures:
                        self.assertRegex(r["rule"], r"(?<!\d)" + figure + r"(?!\d)")

    def test_a_date_makes_no_difference_to_a_rule_issue(self):
        for issue in ("arrest", "scam", "domestic_violence", "privacy_request"):
            with self.subTest(issue):
                self.assertEqual(d.compute_deadline(issue, None, TODAY), d.compute_deadline(issue, D(2025, 1, 1), TODAY))

    def test_wage_rule_follows_the_region(self):
        for region, key, has_six_years in WAGE_BY_REGION:
            for lang in LANGS:
                with self.subTest(f"{region or 'none'}/{lang}"):
                    r = d.compute_deadline("wage_claim", None, TODAY, lang, region=region)
                    self.assertEqual(r["rule"], d.TEXT[lang][key])
                    self.assertEqual(r["short"], d.TEXT[lang]["wage_short_sabah" if has_six_years else "wage_short_other"])

    def test_an_unknown_language_falls_back_to_english(self):
        for lang in ("fr", "", None, "EN", "jp"):
            with self.subTest(repr(lang)):
                self.assertEqual(d.compute_deadline("arrest", None, TODAY, lang)["rule"], d.TEXT["en"]["police_rule"])


class TestParsing(unittest.TestCase):
    def test_dates_that_are_accepted(self):
        for cid, value, expected in (
            ("plain", "2026-12-06", D(2026, 12, 6)),
            ("yesterday", "2026-12-05", D(2026, 12, 5)),
            ("spaces", "  2026-11-30  ", D(2026, 11, 30)),
            ("with-time", "2026-11-30T09:15:00", D(2026, 11, 30)),
            ("with-zulu", "2026-11-30T23:59:59Z", D(2026, 11, 30)),
            ("leap-day", "2024-02-29", D(2024, 2, 29)),
            ("ten-years-less-a-day", "2016-12-07", D(2016, 12, 7)),
            ("first-of-year", "2026-01-01", D(2026, 1, 1)),
        ):
            with self.subTest(cid):
                self.assertEqual(d.parse_date(value, TODAY), expected)

    def test_dates_that_are_refused(self):
        for cid, value in (
            ("tomorrow", "2026-12-07"), ("next-year", "2027-01-01"), ("too-old", "2016-12-05"),
            ("far-past", "1999-05-05"), ("not-a-leap-year", "2026-02-29"), ("month-13", "2026-13-01"),
            ("day-zero", "2026-12-00"), ("words", "last Tuesday"), ("slashes", "06/12/2026"),
            ("empty", ""), ("none", None), ("number", 20261205), ("list", ["2026-12-05"]),
            ("dict", {"d": "2026-12-05"}), ("true", True), ("blank", "   "), ("short", "2026-12"),
            ("us-style", "12-05-2026"), ("malay-text", "semalam"), ("zh-text", "昨天"),
        ):
            with self.subTest(cid):
                self.assertIsNone(d.parse_date(value, TODAY))

    def test_notice_end_may_be_in_the_future_but_only_for_a_year(self):
        for cid, value, expected in (
            ("today", "2026-12-06", D(2026, 12, 6)), ("next-month", "2027-01-06", D(2027, 1, 6)),
            ("just-inside-a-year", "2027-12-06", D(2027, 12, 6)), ("a-month-ago", "2026-11-06", D(2026, 11, 6)),
        ):
            with self.subTest(cid):
                self.assertEqual(d.parse_notice_end(value, TODAY), expected)
        for cid, value in (("a-day-too-far", "2027-12-07"), ("ten-years-gone", "2016-12-05"), ("junk", "soon"),
                           ("none", None), ("int", 5)):
            with self.subTest(cid):
                self.assertIsNone(d.parse_notice_end(value, TODAY))


class TestWallClock(unittest.TestCase):
    def test_malaysia_time_decides_the_day(self):
        utc = dt.timezone.utc
        for cid, now, expected in (
            ("noon-utc", dt.datetime(2026, 12, 6, 4, 0, tzinfo=utc), D(2026, 12, 6)),
            ("just-before-midnight-myt", dt.datetime(2026, 12, 6, 15, 59, tzinfo=utc), D(2026, 12, 6)),
            ("midnight-myt", dt.datetime(2026, 12, 6, 16, 0, tzinfo=utc), D(2026, 12, 7)),
            ("year-end-evening-utc", dt.datetime(2026, 12, 31, 17, 30, tzinfo=utc), D(2027, 1, 1)),
            ("leap-eve", dt.datetime(2028, 2, 28, 16, 5, tzinfo=utc), D(2028, 2, 29)),
            ("early-morning-utc", dt.datetime(2026, 3, 1, 0, 0, tzinfo=utc), D(2026, 3, 1)),
            ("other-zone-in", dt.datetime(2026, 12, 6, 23, 30, tzinfo=dt.timezone(dt.timedelta(hours=-8))), D(2026, 12, 7)),
        ):
            with self.subTest(cid):
                self.assertEqual(d.today_myt(now), expected)

    def test_add_years(self):
        for cid, start, years, expected in (
            ("ordinary", D(2026, 12, 6), 3, D(2029, 12, 6)), ("leap-to-common", D(2024, 2, 29), 1, D(2025, 2, 28)),
            ("leap-to-leap", D(2024, 2, 29), 4, D(2028, 2, 29)), ("zero", D(2026, 5, 5), 0, D(2026, 5, 5)),
            ("year-end", D(2026, 12, 31), 1, D(2027, 12, 31)), ("negative", D(2026, 12, 6), -10, D(2016, 12, 6)),
        ):
            with self.subTest(cid):
                self.assertEqual(d.add_years(start, years), expected)


class TestFormatting(unittest.TestCase):
    def test_dates_in_each_language(self):
        for cid, day, lang, expected in (
            ("en", D(2026, 12, 6), "en", "6 Dec 2026"), ("en-single", D(2027, 1, 1), "en", "1 Jan 2027"),
            ("ms-march", D(2027, 3, 9), "ms", "9 Mac 2027"), ("ms-may", D(2027, 5, 31), "ms", "31 Mei 2027"),
            ("ms-aug", D(2027, 8, 2), "ms", "2 Ogo 2027"), ("ms-oct", D(2026, 10, 10), "ms", "10 Okt 2026"),
            ("ms-dec", D(2026, 12, 25), "ms", "25 Dis 2026"), ("zh", D(2026, 12, 6), "zh", "2026年12月6日"),
            ("zh-single", D(2027, 2, 3), "zh", "2027年2月3日"), ("ta-uses-english", D(2026, 12, 6), "ta", "6 Dec 2026"),
        ):
            with self.subTest(cid):
                self.assertEqual(d.fmt(day, lang), expected)

    def test_iso_dates_in_text_become_readable(self):
        for cid, text, lang, expected in (
            ("one", "Last day is 2027-02-04.", "en", "Last day is 4 Feb 2027."),
            ("two", "From 2026-11-01 until 2026-12-31", "en", "From 1 Nov 2026 until 31 Dec 2026"),
            ("malay", "Tarikh akhir 2027-03-09", "ms", "Tarikh akhir 9 Mac 2027"),
            ("chinese", "最后日期 2027-05-20 之前", "zh", "最后日期 2027年5月20日 之前"),
            ("tamil", "கடைசி நாள் 2027-08-02", "ta", "கடைசி நாள் 2 Aug 2027"),
            ("impossible-date-left-alone", "Born 2026-02-30 they say", "en", "Born 2026-02-30 they say"),
            ("not-a-date", "Case 12345-67-89 filed", "en", "Case 12345-67-89 filed"),
            ("already-readable", "Last day 4 Feb 2027", "en", "Last day 4 Feb 2027"),
            ("longer-number-run", "Ref 2026-12-06-01", "en", "Ref 2026-12-06-01"),
            ("no-dates", "Nothing to change here", "ms", "Nothing to change here"),
        ):
            with self.subTest(cid):
                self.assertEqual(d.humanize(text, lang), expected)

    def test_humanize_leaves_other_types_alone(self):
        for value in (None, 5, ["2026-12-06"], {"a": "2026-12-06"}):
            with self.subTest(repr(value)):
                self.assertIs(d.humanize(value), value)


class TestOrder(unittest.TestCase):
    def test_most_urgent_first(self):
        def r(kind, status, left=0):
            return {"kind": kind, "status": status, "days_left": left}

        ranked = [r("date", "open", 3), r("date", "today", 0), r("rule", "urgent"), r("date", "passed", -4),
                  r("need_date", "unknown"), r("rule", "info"), r("date", "open", 40)]
        got = sorted(ranked, key=d.urgency)
        self.assertEqual([x["status"] for x in got], ["today", "open", "open", "urgent", "passed", "unknown", "info"])
        self.assertEqual([x.get("days_left") for x in got[:3]], [0, 3, 40])


class TestTheFourLanguagesAgree(unittest.TestCase):
    def test_every_language_has_every_key(self):
        keys = set(d.TEXT["en"])
        for lang in LANGS:
            with self.subTest(lang):
                self.assertEqual(set(d.TEXT[lang]), keys)
                self.assertTrue(all(isinstance(v, str) and v.strip() for v in d.TEXT[lang].values()))

    def test_the_figures_match_in_every_language(self):
        """Every whole number in the English rule is in the other three (8am and 30th count as 8 and 30)."""
        numbers = lambda s: set(re.findall(r"\d+", re.sub(r"\{\w\}", "", s)))  # noqa: E731
        for key, english in d.TEXT["en"].items():
            for lang in ("ms", "zh", "ta"):
                with self.subTest(f"{key}/{lang}"):
                    missing = numbers(english) - numbers(d.TEXT[lang][key])
                    self.assertEqual(missing, set(), f"{key} in {lang} lacks {missing}")

    def test_placeholders_survive_translation(self):
        for lang in LANGS:
            with self.subTest(lang):
                self.assertIn("{n}", d.TEXT[lang]["left"])
                self.assertIn("{d}", d.TEXT[lang]["left"])


class TestRulesMatchTheFacts(unittest.TestCase):
    """The figure in each rule text must be one the verified facts state (CLAUDE.md)."""

    @classmethod
    def setUpClass(cls):
        cls.facts = factsload.load_index()

    def fact(self, fact_id):
        return self.facts[fact_id]["text"].lower()

    def test_figures(self):
        for cid, fact_id, words, rule, figure in (
            ("dismissal-60-days", "EMP-28", ("sixty days",), "dismissal_rule", "60"),
            ("dismissal-notice", "EMP-28", ("notice period",), "dismissal_notice_rule", "60"),
            ("consumer-3-years", "CON-3", ("three years",), "consumer_rule", "3"),
            ("police-24-hours", "POL-2", ("24 hours",), "police_rule", "24"),
            ("police-s117", "POL-7", ("117",), "police_rule", "117"),
            ("scam-997", "SCAM-1", ("997",), "scam_rule", "997"),
            ("scam-997-fresh-incidents", "SCAM-3", ("997",), "scam_rule", "997"),
            ("sabah-six-years", "SBH-2", ("six years",), "wage_rule_sabah", "six years"),
            ("homebuyer-12-months", "HOU-3", ("12 months",), "homebuyer_rule", "12"),
        ):
            with self.subTest(cid):
                for word in words:
                    self.assertIn(word, self.fact(fact_id))
                self.assertIn(figure, d.TEXT["en"][rule])

    def test_the_facts_the_rules_lean_on_exist_and_have_a_source(self):
        for fact_id in ("EMP-28", "CON-3", "POL-2", "POL-7", "SCAM-1", "SCAM-3", "SBH-2", "HOU-3", "PDPA-3", "DV-4"):
            with self.subTest(fact_id):
                self.assertIn(fact_id, self.facts)
                self.assertTrue(self.facts[fact_id]["source_url"].startswith("https://"))


if __name__ == "__main__":
    unittest.main()

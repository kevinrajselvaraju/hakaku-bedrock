"""Case bank 3, family 2: the deadline calendar, swept over hundreds of different dates (backend/deadlines.py).

The expected answer is worked out here a different way from the code: day numbers (date.toordinal) for a window counted in days,
and explicit month and day rules for a window counted in years (29 February moves to 28 February). Every row uses a different
pair of dates, drawn from a fixed seed over 2016 to 2032, so leap days, month ends, year ends and every status are all hit.
"""
import datetime as dt
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import deadlines as d  # noqa: E402

D = dt.date


def expected_days(event, today, days):
    last_ord = event.toordinal() + days
    left = last_ord - today.toordinal()
    status = "passed" if left < 0 else "today" if left == 0 else "open"
    return D.fromordinal(last_ord), left, status


def expected_years(event, today, years):
    y = event.year + years
    month, day = event.month, event.day
    if month == 2 and day == 29 and not (y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)):
        day = 28
    last = D(y, month, day)
    left = last.toordinal() - today.toordinal()
    return last, left, "passed" if left < 0 else "today" if left == 0 else "open"


def random_pairs(name, n, span_before=130, span_after=3):
    r = g.rng(name)
    out, seen = [], set()
    while len(out) < n:
        today = D.fromordinal(r.randint(D(2016, 1, 1).toordinal(), D(2032, 12, 31).toordinal()))
        event = D.fromordinal(today.toordinal() - r.randint(-span_after, span_before))
        if (today, event) not in seen:
            seen.add((today, event))
            out.append((today, event))
    return out


def years_pairs(name, n):
    r = g.rng(name)
    out, seen = [], set()
    while len(out) < n:
        today = D.fromordinal(r.randint(D(2018, 1, 1).toordinal(), D(2032, 12, 31).toordinal()))
        # events from about 3 years ago, within a few weeks either side, plus leap-day events
        event = D.fromordinal(today.toordinal() - r.randint(1060, 1130))
        if r.random() < 0.2:
            leap = r.choice([2016, 2020, 2024, 2028])
            event = D(leap, 2, 29)
            today = D(leap + 3, r.choice([1, 2, 3]), r.randint(1, 27))
        if (today, event) not in seen:
            seen.add((today, event))
            out.append((today, event))
    return out


def boundary_pairs():
    """Pairs aimed at the edges: the last day, a day either side, and windows that end on 29 February, a month end and a year end."""
    rows = []
    for last in (D(2024, 2, 29), D(2028, 2, 29), D(2032, 2, 29), D(2026, 12, 31), D(2027, 1, 1), D(2026, 2, 28), D(2025, 3, 1), D(2027, 6, 30)):
        event = D.fromordinal(last.toordinal() - 60)
        for shift in (-61, -2, -1, 0, 1, 2, 30):
            rows.append((D.fromordinal(last.toordinal() + shift), event))
    return rows


DISMISSAL = sorted(set(random_pairs("dismissal", 150) + boundary_pairs()))
NOTICE = []
_r = g.rng("notice")
for i, (today, event) in enumerate(random_pairs("notice", 90, 120, 0)):
    NOTICE.append((today, event, D.fromordinal(event.toordinal() + _r.randint(-20, 60))))
CONSUMER = years_pairs("consumer", 90)


class TestDismissalWindow(unittest.TestCase):
    def test_every_row_is_different(self):
        self.assertEqual(len(DISMISSAL), len(set(DISMISSAL)))

    def test_sixty_days_from_the_dismissal(self):
        for today, event in DISMISSAL:
            last, left, status = expected_days(event, today, 60)
            lang = g.LANGS[(today.toordinal() + event.toordinal()) % 4]
            with self.subTest(f"{event}->{today}"):
                r = d.compute_deadline("unfair_dismissal", event, today, lang)
                self.assertEqual((r["last_day"], r["days_left"], r["status"]), (last.isoformat(), left, status))
                self.assertEqual(r["last_day_label"], d.fmt(last, lang))
                if status == "open":
                    self.assertIn(str(left), r["headline"])
                else:
                    self.assertEqual(r["headline"], d.TEXT[lang][status])

    def test_every_status_is_reached(self):
        seen = {expected_days(e, t, 60)[2] for t, e in DISMISSAL}
        self.assertEqual(seen, {"passed", "today", "open"})

    def test_leap_days_and_year_ends_are_in_the_sweep(self):
        lasts = [D.fromordinal(e.toordinal() + 60) for t, e in DISMISSAL]
        self.assertTrue(any((x.month, x.day) == (2, 29) for x in lasts), "no window ends on 29 February")
        self.assertTrue(any(x.year != e.year for x, (t, e) in zip(lasts, DISMISSAL)), "no window crosses a year end")
        self.assertTrue(any(x.day == 1 for x in lasts) and any(x.day in (28, 29, 30, 31) for x in lasts), "no month end or start")


class TestNoticeWindow(unittest.TestCase):
    def test_sixty_days_from_the_end_of_notice_when_it_is_not_before_the_dismissal(self):
        for today, event, notice in NOTICE:
            start = notice if notice >= event else event
            last, left, status = expected_days(start, today, 60)
            lang = g.LANGS[(today.toordinal() + notice.toordinal()) % 4]
            with self.subTest(f"{event}/{notice}->{today}"):
                r = d.compute_deadline("unfair_dismissal", event, today, lang, notice)
                self.assertEqual((r["last_day"], r["days_left"], r["status"]), (last.isoformat(), left, status))
                rule = "dismissal_notice_rule" if notice >= event else "dismissal_rule"
                self.assertEqual(r["rule"], d.TEXT[lang][rule])

    def test_every_row_is_different(self):
        self.assertEqual(len(NOTICE), len({(t, e, n) for t, e, n in NOTICE}))


class TestConsumerWindow(unittest.TestCase):
    def test_three_years_from_the_purchase(self):
        for today, event in CONSUMER:
            last, left, status = expected_years(event, today, 3)
            lang = g.LANGS[(today.toordinal() + event.toordinal()) % 4]
            with self.subTest(f"{event}->{today}"):
                r = d.compute_deadline("consumer_claim", event, today, lang)
                self.assertEqual((r["last_day"], r["days_left"], r["status"]), (last.isoformat(), left, status))

    def test_leap_day_purchases_are_in_the_sweep(self):
        self.assertGreaterEqual(sum(1 for t, e in CONSUMER if (e.month, e.day) == (2, 29)), 10)


class TestMalaysiaClock(unittest.TestCase):
    def test_the_day_in_malaysia_for_every_half_hour_around_midnight(self):
        r = g.rng("clock")
        rows = []
        for _ in range(80):
            day = D.fromordinal(r.randint(D(2020, 1, 1).toordinal(), D(2032, 12, 30).toordinal()))
            minutes = r.randint(0, 24 * 60 - 1)
            rows.append(dt.datetime(day.year, day.month, day.day, tzinfo=dt.timezone.utc) + dt.timedelta(minutes=minutes))
        for now in sorted(set(rows)):
            # UTC+8: from 16:00 UTC the Malaysian date is already the next day
            expected = (now + dt.timedelta(hours=8)).date()
            with self.subTest(now.isoformat()):
                self.assertEqual(d.today_myt(now), expected)

    def test_other_time_zones_are_converted(self):
        r = g.rng("zones")
        for _ in range(30):
            offset = r.choice([-12, -8, -5, 0, 1, 5, 8, 9, 13])
            tz = dt.timezone(dt.timedelta(hours=offset))
            local = dt.datetime(2026, r.randint(1, 12), r.randint(1, 28), r.randint(0, 23), r.randint(0, 59), tzinfo=tz)
            with self.subTest(local.isoformat()):
                self.assertEqual(d.today_myt(local), (local.astimezone(dt.timezone.utc) + dt.timedelta(hours=8)).date())


class TestDateParsing(unittest.TestCase):
    TODAY = D(2026, 12, 6)

    def rows(self):
        r = g.rng("parse")
        out, seen = [], set()
        shapes = ["{}", " {} ", "{}T09:15:00", "{}T23:59:59Z", "{} 10:00", "\t{}\n"]
        while len(out) < 120:
            day = D.fromordinal(self.TODAY.toordinal() + r.randint(-4200, 40))
            text = r.choice(shapes).format(day.isoformat())
            if text not in seen:
                seen.add(text)
                out.append((day, text))
        return out

    def test_a_date_inside_the_last_ten_years_and_not_in_the_future_is_accepted(self):
        oldest = d.add_years(self.TODAY, -10)
        for day, text in self.rows():
            ok = oldest <= day <= self.TODAY
            with self.subTest(text):
                got = d.parse_date(text, self.TODAY)
                self.assertEqual(got, day if ok else None)

    def test_notice_end_may_be_up_to_a_year_ahead(self):
        r = g.rng("notice-parse")
        oldest, newest = d.add_years(self.TODAY, -10), d.add_years(self.TODAY, 1)
        for _ in range(80):
            day = D.fromordinal(self.TODAY.toordinal() + r.randint(-4100, 420))
            with self.subTest(day.isoformat()):
                self.assertEqual(d.parse_notice_end(day.isoformat(), self.TODAY), day if oldest <= day <= newest else None)

    def test_text_that_is_not_a_date_is_refused(self):
        r = g.rng("not-dates")
        junk = set()
        words = ["yesterday", "semalam", "昨天", "நேற்று", "last week", "tomorrow", "n/a", "unknown", "soon", "12-2026", "2026", "2026-13-01", "2026-00-10", "2026-02-30", "99999-99-99"]
        for _ in range(60):
            junk.add(r.choice(words) + r.choice(["", " ", "!", "?", " 1", "x"]) + r.choice(["", "", "."]))
        for text in sorted(junk):
            with self.subTest(text):
                self.assertIsNone(d.parse_date(text, self.TODAY))


if __name__ == "__main__":
    unittest.main()

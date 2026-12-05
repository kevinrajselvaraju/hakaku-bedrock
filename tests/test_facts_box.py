"""facts_box.md goes into the model prompt, so it must agree with deadlines.py.

Deadlines are computed in code: the facts box must never ask the model to work
out dates, and every limit it states must match the countdown the user sees.
"""
import datetime as dt
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import deadlines as D  # noqa: E402
import factsload  # noqa: E402

TODAY = dt.date(2026, 12, 5)
EVENT = dt.date(2026, 11, 1)
with open(os.path.join(os.path.dirname(__file__), "..", "backend", "facts_box.md"), encoding="utf-8") as _f:
    BOX = _f.read()


def deadline_clause(topic):
    """The 'topic = rule' clause for one topic in the 'Deadlines:' paragraph."""
    line = next(x for x in BOX.splitlines() if x.startswith("Deadlines:"))
    for clause in line[len("Deadlines:"):].split(";"):
        name, sep, rule = clause.partition("=")
        if sep and topic in name.lower():
            return rule
    raise AssertionError(f"no deadline clause for {topic!r}")


class TestFactsBox(unittest.TestCase):
    def test_never_asks_model_to_compute_dates(self):
        found = re.findall(r"(?:comput|calculat|work\w* out)\w*[^.]*?\b(?:date|deadline|day)\w*", BOX, re.I)
        self.assertEqual(found, [])
        self.assertNotRegex(BOX, r"(?i)state it as a date|deadline has passed")

    def test_never_denies_the_gig_filing_deadline(self):
        for sentence in re.split(r"(?<=\.)\s+", BOX):
            if "gig" in sentence.lower():
                self.assertNotRegex(sentence, r"(?i)\bno\b[^.]*\bdeadline")

    def test_unfair_dismissal_limit_matches_code(self):
        r = D.compute_deadline("unfair_dismissal", EVENT, TODAY)
        days = (dt.date.fromisoformat(r["last_day"]) - EVENT).days
        self.assertIn(f"{days} days", deadline_clause("unfair dismissal"))

    def test_gig_limit_matches_code(self):
        self.assertIn("60 days", D.compute_deadline("gig_deactivation", None, TODAY)["rule"])
        self.assertIn("60 days", deadline_clause("gig"))

    def test_police_limit_matches_code(self):
        self.assertIn("24 hours", D.compute_deadline("arrest", None, TODAY)["rule"])
        self.assertIn("24 hours", deadline_clause("police"))

    def test_consumer_limit_matches_code(self):
        r = D.compute_deadline("consumer_claim", EVENT, TODAY)
        years = dt.date.fromisoformat(r["last_day"]).year - EVENT.year
        # The three-year limit now lives in the cited consumer facts (CON-3), not in the box.
        words = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
        self.assertIn(f"within {words[years]} years", factsload.load_index()["CON-3"]["text"])


if __name__ == "__main__":
    unittest.main()

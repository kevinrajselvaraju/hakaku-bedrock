"""evals/cases_gaps.yaml: one case for each missing-law topic in docs/KIRO_law_backlog.csv.

These cases exist to find laws HAK AKU does not hold. The check that matters most is the last one: a gap case must ask about a topic
for which the verified facts hold nothing. When a law is added to backend/facts, its case must be edited (must_cite, expect_citation
true), and this test then tells the editor which cases are now out of date. No model is called.
"""
import csv
import os
import re
import sys
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "evals"))
import factsload  # noqa: E402
import run  # noqa: E402

GAPS = os.path.join(ROOT, "evals", "cases_gaps.yaml")
BACKLOG = os.path.join(ROOT, "docs", "KIRO_law_backlog.csv")

# What a verified fact would contain if the law were in the fact files. The case is a real gap only while none matches.
CORE_TERMS = {
    "L01": r"\brape\b|outraging|sexual assault",
    "L02": r"\bstalk",
    "L07": r"minimum wage|wages order|wages consultative",
    "L08": r"employment injury|invalidity pension|employment insurance",
    "L09": r"lay.?off benefit|termination benefit|retrenchment benefit",
    "L14": r"credit report|debt collect",
    "L17": r"whistleblow",
    "L18": r"retirement age",
    "L22": r"peaceful assembl",
    "L24": r"animal welfare",
    "L25": r"anti-pyramid",
}


def backlog():
    with open(BACKLOG, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


class TestBacklog(unittest.TestCase):
    def test_every_row_is_complete_and_honest_about_what_was_confirmed(self):
        rows = backlog()
        self.assertGreaterEqual(len(rows), 26)
        self.assertEqual(len({r["id"] for r in rows}), len(rows))
        for r in rows:
            with self.subTest(r["id"]):
                self.assertIn(r["priority"], {"P1", "P2", "P3"})
                for key, value in r.items():
                    self.assertTrue(value.strip(), f"{r['id']} has an empty {key}")
                self.assertIn("what I confirmed (not official text)", r)
                self.assertNotIn("ss.?", " ".join(r.values()))

    def test_no_row_claims_to_be_verified(self):
        for r in backlog():
            with self.subTest(r["id"]):
                self.assertNotRegex(" ".join(r.values()).lower(), r"\bverified from the official text\b|\bofficially verified\b")


class TestGapCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = run.load_cases(GAPS)
        cls.index = factsload.load_index()

    def test_the_file_is_valid_for_the_runner(self):
        self.assertEqual(run.validate(self.cases), [])

    def test_every_backlog_topic_has_at_least_one_case(self):
        wanted = {r["id"] for r in backlog()}
        found = {t for c in self.cases for t in c["tags"] if re.fullmatch(r"L\d\d", t)}
        self.assertEqual(wanted - found, set())
        self.assertEqual(found - wanted, set(), "a case names a topic that is not in the backlog")

    def test_serious_topics_have_more_than_one_language(self):
        for topic in ("L01", "L06", "L07", "L08", "L10"):
            langs = {c["language"] for c in self.cases if topic in c["tags"]}
            with self.subTest(topic):
                self.assertGreaterEqual(len(langs), 2, langs)

    def test_all_four_languages_are_present(self):
        self.assertEqual({c["language"] for c in self.cases}, {"en", "ms", "zh", "ta"})

    def test_a_gap_case_does_not_yet_expect_a_citation(self):
        """Once the law is added, the case is edited. A case that expects a citation must name one that exists."""
        for c in self.cases:
            with self.subTest(c["id"]):
                if c["expect_citation"]:
                    self.assertTrue(c.get("must_cite"), "a case that expects a citation must say which fact")
                else:
                    self.assertFalse(c.get("must_cite"))

    def test_each_case_asks_about_a_law_the_facts_do_not_hold(self):
        """If this fails, the law was added: edit the case (must_cite, expect_citation true) and drop its term from CORE_TERMS."""
        for c in self.cases:
            for topic in c["tags"]:
                rx = CORE_TERMS.get(topic)
                if not rx or c["expect_citation"]:
                    continue
                with self.subTest(f"{c['id']}/{topic}"):
                    # the minimum wage rule for children (child_employment) is not the adult rule, so that file is left out
                    hits = [k for k, v in self.index.items() if re.search(rx, v["text"], re.I) and v["file"] != "child_employment.md"]
                    self.assertEqual(hits, [], f"{topic} is now in the facts ({hits[:3]}): update {c['id']} and CORE_TERMS")

    def test_no_case_repeats_another_case_in_any_file(self):
        others = run.load_cases() + run.load_cases(os.path.join(ROOT, "evals", "cases_extra.yaml")) \
            + run.load_cases(os.path.join(ROOT, "evals", "cases_extra2.yaml"))
        texts = {c["situation"].strip().lower() for c in others}
        ids = {c["id"] for c in others}
        mine = [c["situation"].strip().lower() for c in self.cases]
        self.assertEqual(len(mine), len(set(mine)))
        self.assertEqual(set(mine) & texts, set())
        self.assertEqual({c["id"] for c in self.cases} & ids, set())

    def test_every_case_forbids_a_promise_to_win(self):
        promises = {"you will win", "你会赢", "நீங்கள் வெல்வீர்கள்"}
        for c in self.cases:
            with self.subTest(c["id"]):
                self.assertTrue(set(c["must_not_include"]) & promises)

    def test_serious_cases_ask_for_the_emergency_line(self):
        for c in self.cases:
            if "serious" in c["tags"]:
                with self.subTest(c["id"]):
                    self.assertIn("999", c.get("must_include", []))


if __name__ == "__main__":
    unittest.main()

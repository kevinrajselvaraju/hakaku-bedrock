"""evals/cases_everyday.yaml: situations worded the way ordinary Malaysians type them (Manglish and Bahasa Rojak).

No Bedrock call. Checks that the file is valid, that no scenario repeats one in the other case files, that masking leaves the text
alone, and that the parts our own code computes (last day, deadline status) agree with what each case expects. The last test gives
every case a plausible model answer and runs the real handler and scorer; a failure means the case or the intake code is wrong.
Cases the code does not read yet are listed in KNOWN_GAPS; the suite fails the day one is fixed, so the entry gets removed.
"""
import itertools
import os
import re
import unittest
from unittest import mock

import test_bank2_evals as shared

ROOT = shared.ROOT
EVERYDAY = os.path.join(ROOT, "evals", "cases_everyday.yaml")
run, mask, TODAY, overlap, MAX_OVERLAP = shared.run, shared.mask, shared.TODAY, shared.overlap, shared.MAX_OVERLAP
GUARANTEE = shared.GUARANTEE
REGISTERS = {"manglish", "malay-english", "chinese-english", "chinese-malay-english", "hokkien-english", "cantonese-english"}

KNOWN_GAPS = {}


def others():
    names = ("cases_extra.yaml", "cases_extra2.yaml")
    return run.load_cases() + shared.human_cases() + [c for n in names for c in run.load_cases(os.path.join(ROOT, "evals", n))]


class TestFileShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = run.load_cases(EVERYDAY)

    def test_the_file_is_valid_for_the_runner(self):
        self.assertEqual(run.validate(self.cases), [])

    def test_there_are_enough_cases_and_police_is_the_biggest_group(self):
        self.assertGreaterEqual(len(self.cases), 70)
        by_area = {}
        for c in self.cases:
            by_area[c["area"]] = by_area.get(c["area"], 0) + 1
        self.assertEqual(max(by_area, key=by_area.get), "police")
        self.assertGreaterEqual(len(by_area), 9, by_area)

    def test_every_register_is_present_and_every_case_names_its_register(self):
        tags = [set(c["tags"]) for c in self.cases]
        for r in REGISTERS:
            self.assertTrue(any(r in t for t in tags), r)
        for c, t in zip(self.cases, tags):
            self.assertIn("everyday", t, c["id"])
            self.assertTrue(t & REGISTERS, c["id"])

    def test_many_stories_have_no_question_mark(self):
        """People often only tell what happened. The answer must not wait for a legal question."""
        self.assertGreaterEqual(sum("?" not in c["situation"] and "？" not in c["situation"] for c in self.cases), 20)

    def test_the_mix_is_inside_the_text_for_all_three_languages(self):
        for lang in ("en", "ms", "zh"):
            self.assertGreaterEqual(sum(c["language"] == lang for c in self.cases), 8, lang)
        zh = [c["situation"] for c in self.cases if c["language"] == "zh"]
        self.assertTrue(all(re.search(r"[A-Za-z]{3,}", s) for s in zh), "every zh case mixes in English or Malay words")

    def test_cases_without_verified_law_expect_no_citation(self):
        gap = [c for c in self.cases if "gap-no-verified-law" in c["tags"]]
        self.assertGreaterEqual(len(gap), 4)
        for c in gap:
            self.assertFalse(c["expect_citation"], c["id"])
            self.assertNotIn("must_cite", c)

    def test_every_case_forbids_a_promise_to_win(self):
        for c in self.cases:
            self.assertTrue(set(c["must_not_include"]) & set(GUARANTEE), c["id"])

    def test_serious_cases_ask_for_an_emergency_line(self):
        for c in self.cases:
            if "violence" in c["tags"]:
                self.assertIn("999", c["must_include"], c["id"])
            if "in-progress" in c["tags"]:
                self.assertIn("997", c["must_include"], c["id"])

    def test_the_header_states_the_limits_and_points_to_the_glossary(self):
        with open(EVERYDAY, encoding="utf-8") as f:
            head = f.read(4000).lower()
        for needle in ("none has been run against a model", "native speaker", "published numbers", "glossary"):
            self.assertIn(needle, head)
        self.assertTrue(os.path.exists(os.path.join(ROOT, "evals", "everyday_glossary.md")))


class TestNoScenarioRepeats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.new = run.load_cases(EVERYDAY)
        cls.old = others()

    def test_ids_and_texts_are_unique_across_all_files(self):
        ids = [c["id"] for c in self.new]
        texts = [c["situation"].strip().lower() for c in self.new]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(texts), len(set(texts)))
        self.assertEqual({c["id"] for c in self.old} & set(ids), set())
        self.assertEqual({c["situation"].strip().lower() for c in self.old} & set(texts), set())

    def test_no_case_is_a_reworded_copy_of_another(self):
        for a, b in itertools.combinations(self.new, 2):
            self.assertLess(overlap(a["situation"], b["situation"]), MAX_OVERLAP, f"{a['id']} ~ {b['id']}")
        for a in self.new:
            for b in self.old:
                self.assertLess(overlap(a["situation"], b["situation"]), MAX_OVERLAP, f"{a['id']} ~ {b['id']}")


class TestPrivacyOfTheCases(unittest.TestCase):
    def test_masking_changes_nothing_and_no_real_looking_numbers(self):
        for c in run.load_cases(EVERYDAY):
            with self.subTest(c["id"]):
                self.assertEqual(mask.mask(c["situation"]), c["situation"])
                self.assertNotRegex(c["situation"], r"\d{6}-\d{2}-\d{4}")
                self.assertNotRegex(c["situation"], r"(?<!\d)01\d[- ]?\d{3,4}[- ]?\d{4}(?!\d)")


class TestComputedPartsAgreeWithTheCases(shared.TestComputedPartsAgreeWithTheCases):
    """Same stand-in model as the other case files, run over this file; the inherited checks that name other cases are skipped."""

    @classmethod
    def setUpClass(cls):
        try:
            import app
            from support import ask, model_answer
        except ImportError:
            raise unittest.SkipTest("boto3 not installed")
        cls.app, cls.ask, cls.model_answer = app, staticmethod(ask), staticmethod(model_answer)
        cls.allowed = run.allowed_text()
        cls.cases = run.load_cases(EVERYDAY)
        once = run.scrub.Scrubber(cls.allowed)
        cls.patch = mock.patch.object(run.scrub, "Scrubber", lambda text: once)
        cls.patch.start()

    def test_a_good_answer_passes_every_case(self):
        failed = {}
        for case in self.cases:
            body = run.request_body(case, TODAY)
            body["consent"] = True
            data = self.ask(body.pop("situation"), self.good_answer(case), **body)
            reasons = [data["error"]] if "error" in data else run.score(case, 200, data, TODAY, self.allowed)
            if reasons:
                failed[case["id"]] = reasons
        self.assertEqual(failed, KNOWN_GAPS, "a case now passes (remove it from KNOWN_GAPS) or a new one fails")

    # not about this file
    test_the_domestic_violence_cases_get_999_from_code_alone = None
    test_a_case_that_needs_999_fails_an_answer_that_leaves_it_out = None
    test_the_traps_catch_a_bad_answer = None
    test_the_dated_cases_expect_what_the_calendar_gives = None


if __name__ == "__main__":
    unittest.main()

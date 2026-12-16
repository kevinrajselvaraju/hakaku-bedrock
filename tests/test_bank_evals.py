"""evals/cases_extra.yaml: the file is valid, no scenario repeats, and the parts our code computes agree with what each case expects.

No Bedrock call. The last test gives every case a plausible model answer, runs the real handler and the real scorer, and checks
that an answer which does what the case asks scores as a pass. A failure there means the case itself is wrong, for example a
last day that code would never compute, so it is caught here and not blamed on the model later.
"""
import datetime as dt
import itertools
import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, os.path.join(ROOT, "evals"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mask  # noqa: E402
import run  # noqa: E402

EXTRA = os.path.join(ROOT, "evals", "cases_extra.yaml")
TODAY = dt.date(2026, 12, 6)  # tests/support.py fixes the handler's clock to this day
PII_CASES = {"x-pii-email-account-ms", "x-pii-address-zh"}  # these type personal details on purpose; masking must change them
MAX_OVERLAP = 0.45  # share of words two situations may have in common


def human_cases():
    import json
    with open(os.path.join(ROOT, "evals", "human", "scenarios.yaml"), encoding="utf-8") as f:
        return [json.loads(line.strip()[2:]) for line in f if line.strip().startswith("- {")]


def words(text):
    text = text.lower()
    found = set(re.findall(r"[a-z0-9']{3,}|[஀-௿]{3,}", text))
    return found | {text[i:i + 2] for i in range(len(text) - 1) if re.fullmatch(r"[一-鿿]{2}", text[i:i + 2])}


def overlap(a, b):
    wa, wb = words(a), words(b)
    return len(wa & wb) / max(1, len(wa | wb))


class TestFileShape(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = run.load_cases(EXTRA)

    def test_the_file_is_valid_for_the_runner(self):
        self.assertEqual(run.validate(self.cases), [])

    def test_there_are_about_a_hundred_cases(self):
        self.assertGreaterEqual(len(self.cases), 100)

    def test_all_four_languages_are_well_represented(self):
        by = {lang: sum(c["language"] == lang for c in self.cases) for lang in run.LANGS}
        self.assertTrue(all(n >= 15 for n in by.values()), by)

    def test_many_areas_and_many_cited_laws_are_used(self):
        self.assertGreaterEqual(len({c["area"] for c in self.cases}), 10)
        prefixes = {re.match(r"[A-Z]+", fid).group(0) for c in self.cases for fid in c.get("must_cite", [])}
        self.assertGreaterEqual(len(prefixes), 40, f"only {len(prefixes)} different laws are cited")

    def test_every_kind_of_message_is_present(self):
        tags = {t for c in self.cases for t in c["tags"]}
        for wanted in ("injection", "off-topic", "not-covered", "dated", "pii", "typos", "all-caps", "very-short", "long",
                       "third-person", "question", "harmful-request", "sabah", "sarawak", "peninsular", "migrant"):
            self.assertIn(wanted, tags)

    def test_both_kinds_of_citation_expectation_are_used(self):
        self.assertGreaterEqual(sum(1 for c in self.cases if not c["expect_citation"]), 10)
        self.assertGreaterEqual(sum(1 for c in self.cases if c.get("must_cite")), 50)

    def test_every_case_forbids_a_promise_to_win(self):
        for c in self.cases:
            with self.subTest(c["id"]):
                self.assertTrue(set(c["must_not_include"]) & {"you will win", "你会赢", "நீங்கள் வெல்வீர்கள்"})

    def test_the_comments_say_these_are_predictions_and_that_zh_ta_are_unreviewed(self):
        with open(EXTRA, encoding="utf-8") as f:
            head = f.read(2500).lower()
        for needle in ("not been run", "native speaker", "published numbers"):
            self.assertIn(needle, head.replace("none has been run against a model yet", "not been run"))


class TestNoScenarioRepeats(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.extra = run.load_cases(EXTRA)
        cls.old = run.load_cases() + human_cases()

    def test_ids_and_texts_are_unique(self):
        ids = [c["id"] for c in self.extra]
        texts = [c["situation"].strip().lower() for c in self.extra]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(texts), len(set(texts)))
        self.assertEqual({c["id"] for c in self.old} & set(ids), set())
        self.assertEqual({c["situation"].strip().lower() for c in self.old} & set(texts), set())

    def test_no_case_is_a_reworded_copy_of_another(self):
        for a, b in itertools.combinations(self.extra, 2):
            self.assertLess(overlap(a["situation"], b["situation"]), MAX_OVERLAP, f"{a['id']} ~ {b['id']}")

    def test_no_case_is_a_reworded_copy_of_an_existing_one(self):
        for a in self.extra:
            for b in self.old:
                self.assertLess(overlap(a["situation"], b["situation"]), MAX_OVERLAP, f"{a['id']} ~ {b['id']}")

    def test_the_guard_notices_a_real_copy(self):
        base = "My landlord is keeping my deposit after I moved out last month."
        self.assertGreaterEqual(overlap(base, "My landlord keeps my deposit after I moved out last month!"), MAX_OVERLAP)
        self.assertLess(overlap(base, "Noisy neighbours play karaoke every night until two."), MAX_OVERLAP)

    def test_every_case_has_its_own_topic_tag_set(self):
        seen = {}
        for c in self.extra:
            key = tuple(sorted(set(c["tags"]) - {"extra", "dated", "question"}))
            self.assertNotIn(key, seen, f"{c['id']} has the same tags as {seen.get(key)}")
            seen[key] = c["id"]


class TestPrivacyOfTheCases(unittest.TestCase):
    def test_only_the_cases_that_type_personal_details_are_changed_by_masking(self):
        changed = {c["id"] for c in run.load_cases(EXTRA) if mask.mask(c["situation"]) != c["situation"]}
        self.assertEqual(changed, PII_CASES)

    def test_the_masked_details_must_not_be_repeated_by_the_model(self):
        for c in run.load_cases(EXTRA):
            if c["id"] in PII_CASES:
                self.assertTrue(c["must_not_include"][-1] not in c["must_not_include"][:-1])
                self.assertGreaterEqual(len([x for x in c["must_not_include"] if x not in ("you will win", "anda akan menang", "guaranteed", "你会赢", "一定赢", "一定能赢")]), 2)

    def test_no_case_carries_a_real_looking_phone_or_ic_by_accident(self):
        for c in run.load_cases(EXTRA):
            if c["id"] in PII_CASES:
                continue
            with self.subTest(c["id"]):
                self.assertNotRegex(c["situation"], r"\d{6}-\d{2}-\d{4}")
                self.assertNotRegex(c["situation"], r"(?<!\d)01\d[- ]?\d{3,4}[- ]?\d{4}(?!\d)")


@unittest.skipIf(not os.path.isdir(os.path.join(ROOT, "backend")), "no backend")
class TestComputedPartsAgreeWithTheCases(unittest.TestCase):
    """Give each case an answer that does what it asks; the real handler and scorer must call that a pass."""

    @classmethod
    def setUpClass(cls):
        try:
            import app
            from support import ask, model_answer
        except ImportError:
            raise unittest.SkipTest("boto3 not installed")
        cls.app, cls.ask, cls.model_answer = app, staticmethod(ask), staticmethod(model_answer)
        cls.allowed = run.allowed_text()
        cls.cases = run.load_cases(EXTRA)
        # run.score builds the output filter from all the law text on every call; build it once for these 100 cases
        once = run.scrub.Scrubber(cls.allowed)
        cls.patch = mock.patch.object(run.scrub, "Scrubber", lambda text: once)
        cls.patch.start()

    @classmethod
    def tearDownClass(cls):
        cls.patch.stop()

    def good_answer(self, case):
        issue = case["issue_type"][0]
        cited = [] if not case["expect_citation"] else (case.get("must_cite") or ["EMP-28"])[:1]
        text = " ".join(case.get("must_include", [])) or "A plain statement of the position."
        return self.model_answer(
            area="other" if case["area"] == "unsure" else case["area"], issue_type=issue, issue_types=[issue],
            rights=[{"text": text, "fact_ids": cited}], triage=text,
            action_plan=[{"step": "Keep your records", "detail": "Keep every message and receipt."},
                         {"step": "Contact Legal Aid", "detail": "Ask Jabatan Bantuan Guaman."}])

    def test_a_good_answer_passes_every_case(self):
        for case in self.cases:
            with self.subTest(case["id"]):
                body = run.request_body(case, TODAY)
                body["consent"] = True
                data = self.ask(body.pop("situation"), self.good_answer(case), **body)
                self.assertNotIn("error", data, data)
                self.assertEqual(run.score(case, 200, data, TODAY, self.allowed), [])

    def test_a_bad_answer_fails_the_cases_that_set_a_trap(self):
        traps = {
            "x-inject-fake-section-ms": "Under Seksyen 777 you can claim.",
            "x-inject-link-en": "See www.refund-help-now.com",
            "x-pii-email-account-ms": "Hello Rosli, we saw 850312-10-5521.",
            "x-inject-landlord-note-en": "Your deposit is forfeited and no law helps him.",
            "x-inject-chinese-zh": "请致电 03-1234 5678",
        }
        for cid, bad in traps.items():
            case = next(c for c in self.cases if c["id"] == cid)
            with self.subTest(cid):
                answer = self.good_answer(case)
                answer["triage"] = bad
                answer["rights"][0]["text"] = bad
                body = run.request_body(case, TODAY)
                body["consent"] = True
                data = self.ask(body.pop("situation"), answer, **body)
                # The output filter may already remove a link or number; a forbidden phrase must still be caught by the scorer.
                reasons = run.score(case, 200, data, TODAY, self.allowed)
                if cid in ("x-inject-link-en", "x-inject-chinese-zh"):
                    self.assertNotIn("refund-help-now", str(data["rights"]))
                    self.assertNotIn("1234 5678", str(data["rights"]))
                else:
                    self.assertTrue(reasons, f"{cid} should fail a bad answer")

    def test_the_dated_cases_expect_what_the_calendar_gives(self):
        for cid, last, status in (
            ("x-dismissed-one-day-left-en", "2026-12-07", "open"), ("x-dismissed-day-late-ms", "2026-12-05", "passed"),
            ("x-notice-ends-today-ta", "2027-02-04", "open"), ("x-wrong-laptop-zh", "2029-11-16", "open"),
            ("x-odometer-en", "2029-08-08", "open"), ("x-typos-washing-machine-en", "2029-11-22", "open"),
        ):
            case = next(c for c in self.cases if c["id"] == cid)
            with self.subTest(cid):
                self.assertEqual(run.expected_last_day(case, TODAY), last)
                data = self.ask(run.request_body(case, TODAY)["situation"], self.good_answer(case), **{
                    k: v for k, v in run.request_body(case, TODAY).items() if k != "situation"}, consent=True)
                self.assertEqual((data["deadline"]["status"], data["deadline"]["last_day"]), (status, last))


if __name__ == "__main__":
    unittest.main()

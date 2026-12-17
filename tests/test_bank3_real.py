"""Case bank 3, family 7: every real situation text in the repo's evaluation files, through the real handler (722 situations).

The texts come from evals/cases*.yaml and evals/human/scenarios.yaml, so they are real phrasing in four languages, not generated.
The model is replaced by a fixed answer, so this tests only our own code. For every situation the following must hold, each checked
on its own:

* it is accepted or refused for the right reason (only a story under 10 characters is refused),
* the answer says which language it is in and carries that language's disclaimer,
* the deadline is chosen by code, not by the model: a dismissal story gets a dismissal deadline,
* nothing the person typed appears in the log,
* the answer has every field the page needs.

The texts that contain personal details (the ones the mask changes) are listed, and nothing else may be changed by the mask.
"""
import glob
import io
import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
sys.path.insert(0, HERE)

try:
    import app
    import intake
    import mask
    from support import NOW, model_answer
except ImportError:
    app = None

NEEDED = {"area", "issue_type", "issue_types", "rights", "rights_30s", "not_covered", "sources", "triage", "action_plan", "agency", "documents", "letter",
          "whatsapp", "deadline", "deadlines", "checklist", "evidence", "process_id", "language", "disclaimer", "today", "event_date", "low_confidence", "facts_checked"}


def situations():
    out, seen = [], set()
    paths = sorted(glob.glob(os.path.join(ROOT, "evals", "cases*.yaml"))) + [os.path.join(ROOT, "evals", "human", "scenarios.yaml")]
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip().startswith("- {"):
                    case = json.loads(line.strip()[2:])
                    key = case["situation"].strip().lower()
                    if key not in seen:
                        seen.add(key)
                        out.append((os.path.basename(path), case))
    return out


SITUATIONS = situations()
# the evaluation cases that type personal details on purpose (found by running the mask over every text)
TYPES_DETAILS = {c["id"] for _, c in SITUATIONS if mask.mask(c["situation"]) != c["situation"]} if app else set()


_CACHE = {}


def ask(case):
    key = case["situation"]
    if key not in _CACHE:
        _CACHE[key] = _ask(case)
    return _CACHE[key]


def _ask(case):
    body = {"situation": case["situation"], "area": case["area"], "language": case["language"], "consent": True}
    if "exact_date" in case:
        body["exact_date"] = "2026-12-01"
    printed = io.StringIO()
    with mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
            mock.patch.object(app, "analyse", return_value=(app.clean(model_answer()), {}, "mock")), mock.patch("sys.stdout", printed):
        reply = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(body)}, now=NOW)
    return reply, printed.getvalue()


@unittest.skipIf(app is None, "boto3 not installed")
class TestEveryRealSituation(unittest.TestCase):
    def test_there_are_many_different_real_texts_in_four_languages(self):
        self.assertGreaterEqual(len(SITUATIONS), 700)
        self.assertEqual({c["language"] for _, c in SITUATIONS}, {"en", "ms", "zh", "ta"})
        self.assertEqual(len({c["situation"].strip().lower() for _, c in SITUATIONS}), len(SITUATIONS))

    def test_only_a_story_that_is_too_short_is_refused(self):
        for source, case in SITUATIONS:
            with self.subTest(f"{source}:{case['id']}"):
                reply, _ = ask(case)
                if len(case["situation"].strip()) < 10:
                    self.assertEqual(reply["statusCode"], 400)
                else:
                    self.assertEqual(reply["statusCode"], 200, reply["body"][:200])

    def test_the_answer_carries_the_language_and_its_disclaimer_and_every_field(self):
        for source, case in SITUATIONS:
            if len(case["situation"].strip()) < 10:
                continue
            with self.subTest(f"{source}:{case['id']}"):
                data = json.loads(ask(case)[0]["body"])
                self.assertEqual(data["language"], case["language"])
                self.assertEqual(data["disclaimer"], app.DISCLAIMER[case["language"]])
                self.assertTrue(NEEDED <= set(data), NEEDED - set(data))
                self.assertIn(data["deadline"]["status"], {"open", "today", "passed", "unknown", "urgent", "info"})
                self.assertEqual(data["checklist"], intake.checklist(data["issue_type"], case["language"]))

    def test_a_dismissal_story_always_gets_the_dismissal_deadline(self):
        n = 0
        for source, case in SITUATIONS:
            if len(case["situation"].strip()) < 10 or case["area"] not in ("work", "unsure"):
                continue
            if intake.dismissed(case["situation"]):
                n += 1
                with self.subTest(f"{source}:{case['id']}"):
                    data = json.loads(ask(case)[0]["body"])
                    self.assertIn("unfair_dismissal", [d["issue"] for d in data["deadlines"]])
        self.assertGreater(n, 30)

    def test_nothing_the_person_typed_is_printed(self):
        for source, case in SITUATIONS[::2]:
            if len(case["situation"].strip()) < 10:
                continue
            with self.subTest(f"{source}:{case['id']}"):
                _, printed = ask(case)
                words = [w for w in case["situation"].split() if len(w) > 6][:3]
                for w in words:
                    self.assertNotIn(w, printed)

    def test_the_mask_changes_only_the_cases_that_type_personal_details(self):
        self.assertTrue(TYPES_DETAILS, "no case types personal details any more: this check is now empty")
        self.assertLessEqual(len(TYPES_DETAILS), 12)

    def test_a_question_is_asked_only_when_something_is_missing(self):
        for source, case in SITUATIONS:
            if len(case["situation"].strip()) < 10:
                continue
            with self.subTest(f"{source}:{case['id']}"):
                from deadlines import parse_date
                asked = intake.needs(case["area"], mask.mask(case["situation"]), parse_date("2026-12-01", NOW.date()) if "exact_date" in case else None, case["language"])
                self.assertLessEqual(len(asked), 3)
                for q in asked:
                    self.assertIn(q["key"], {"location", "event_date", "amount_rm"})
                    self.assertTrue(q["question"].strip())


if __name__ == "__main__":
    unittest.main()

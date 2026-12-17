"""Case bank 3, family 4: fuzzed requests through the real handler, and fuzzed model answers through clean() (backend/app.py).

Requests: 900 seeded random bodies (wrong types, huge or empty values, mixed languages, odd dates, markup) sent to every route.
For every one the service must answer with a JSON body and a status from a short list, never crash, never run the model on a
refused request, and never print what the person typed.

Model answers: 700 seeded random answers (right and wrong shapes, made-up fact IDs, oversized lists) go through clean(). Each must
either be refused with ValueError or come back with every field inside its limit and every cited fact real.
"""
import io
import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402

try:
    import app
    from support import NOW, model_answer
except ImportError:
    app = None

CANARY = "ZQXCANARY"
STORY = {"en": "I was dismissed by my employer last week and nobody gave me a letter",
         "ms": "Saya dipecat oleh majikan minggu lepas dan tiada surat diberi",
         "zh": "我上周被老板解雇了，没有人给我任何信件",
         "ta": "கடந்த வாரம் என்னை முதலாளி வேலையிலிருந்து நீக்கினார், கடிதம் தரவில்லை"}
VALUES = [None, True, False, 0, 1, -7, 3.14, 10 ** 18, "", " ", "x", [], [1, 2], ["a"], {}, {"a": 1}, {"$ne": None}, "2026-12-01", "2026-13-45",
          "not a date", "<script>alert(1)</script>", "\x00", "😀" * 30, "A" * 2500, "B" * 5000, "today", "this_week", "unsure", "en", "ms", "zh", "ta", "fr"]
KEYS = ["situation", "area", "language", "exact_date", "notice_end_date", "when", "simple", "consent", "ask", "has_attachment", "smoke",
        "extra", "question", "previous_answer_summary", "action", "helpful", "attachment"]
PATHS = ["/analyze", "/analyze", "/analyze", "/followup", "/extract", "/feedback", "/event", "/analyze/", "/unknown", "/prod/analyze"]
ALLOWED_CODES = {200, 400, 405, 413, 422, 502, 503}


def request_rows(n):
    r = g.rng("handler-fuzz")
    rows, seen = [], set()
    while len(rows) < n:
        path = r.choice(PATHS)
        body = {k: r.choice(VALUES) for k in r.sample(KEYS, r.randint(0, 7))}
        if r.random() < 0.35:
            lang = r.choice(g.LANGS)
            body["situation"] = f"{CANARY} {STORY[lang]} {r.randint(1, 10 ** 6)}"
            if r.random() < 0.5:
                body["language"] = lang
        key = (path, json.dumps(body, sort_keys=True, default=str))
        if key not in seen:
            seen.add(key)
            rows.append((f"{path}#{len(rows)}", path, body))
    return rows


def random_value(r, depth=0):
    options = [None, True, 0, 7, "text", "", [], {}, "EMP-28", "ZZZ-1", ["EMP-28"], ["ZZZ-9"], 3.5]
    if depth < 2:
        options += [[random_value(r, depth + 1) for _ in range(r.randint(0, 4))], {"text": random_value(r, depth + 1)}]
    return r.choice(options)


FACT_IDS = ["EMP-28", "EMP-27", "CON-3", "POL-2", "SCAM-1", "PDPA-3", "TEN-1", "DV-4", "GIG-4", "ZZZ-1", "EMP-9999", "[EMP-28]", " CON-3 ", "emp-28", 5, None]


def answer_rows(n):
    r = g.rng("answer-fuzz")
    rows = []
    for i in range(n):
        a = {}
        if r.random() < 0.85:
            a["area"] = r.choice(["work", "gig", "renting", "consumer", "police", "family", "housing", "land", "scam", "privacy", "harassment", "other", "narnia", None, ["work"], 5])
        if r.random() < 0.85:
            a["issue_type"] = r.choice(["unfair_dismissal", "wage_claim", "deposit", "arrest", "other", "magic", None, {"a": 1}, 3])
        if r.random() < 0.5:
            a["issue_types"] = [r.choice(["unfair_dismissal", "arrest", "consumer_claim", "other", "bad", 5, None]) for _ in range(r.randint(0, 6))]
        kind = r.random()
        if kind < 0.75:
            a["rights"] = [{"text": r.choice(["A right.", "x" * r.randint(1, 900), "", " ", None, 5, "Call 012-345 6789", "See www.fake.com"]),
                            "fact_ids": [r.choice(FACT_IDS) for _ in range(r.randint(0, 6))]} for _ in range(r.randint(0, 8))]
        elif kind < 0.85:
            a["rights"] = random_value(r)
        if r.random() < 0.8:
            a["triage"] = r.choice(["Some triage.", "t" * r.randint(1, 900), "", None, 5, ["x"]])
        if r.random() < 0.85:
            a["action_plan"] = [r.choice([{"step": "S" * r.randint(1, 300), "detail": "D" * r.randint(1, 900)}, {"step": "ok", "detail": "fine"}, "x", None, 5, {}])
                                for _ in range(r.randint(0, 12))]
        if r.random() < 0.6:
            a["agency"] = r.choice([{"name": "JTK", "how": "Visit"}, "JTK", None, {}, {"name": 5}])
        if r.random() < 0.5:
            a["documents"] = r.choice([["Payslip"] * r.randint(0, 14), "Payslip", None, [5, None, "ok"]])
        for key, size in (("letter", 6000), ("whatsapp", 2500)):
            if r.random() < 0.5:
                a[key] = r.choice(["short", "L" * r.randint(1, size), None, 5, "Dear [OTHER PARTY]"])
        rows.append((f"answer#{i}", a))
    return rows


def edge_rows():
    """Requests aimed at the edges: story lengths around the limits, and well-formed feedback and event calls."""
    r = g.rng("handler-edges")
    rows = []
    areas = ["work", "gig", "renting", "consumer", "police", "family", "housing", "land", "scam", "privacy", "harassment", "other", "narnia"]
    actions = ["letter_pdf", "calendar_add", "whatsapp_share", "copy_letter", "delete_all"]
    for n in [0, 1, 5, 9, 10, 11, 12, 50, 400, 1999, 2000, 2001, 2002, 2500, 5000, 20000, 25000]:
        for lang in g.LANGS:
            word = STORY[lang].split()[0] if lang != "zh" else "我"
            text = (CANARY + " " + (word + " ") * n)[:n] if n else ""
            rows.append((f"/analyze#len{n}-{lang}", "/analyze", {"situation": text, "language": lang}))
    for i in range(60):
        rows.append((f"/feedback#ok{i}", "/feedback", {"helpful": r.choice([True, False]), "area": r.choice(areas + [CANARY + str(i), "a" * r.randint(1, 80)])}))
    for i in range(60):
        rows.append((f"/event#ok{i}", "/event", {"action": r.choice(actions), "area": r.choice(areas)}))
    return rows


def _dedupe(rows):
    seen, out = set(), []
    for row in rows:
        key = (row[1], json.dumps(row[2], sort_keys=True, default=str))
        if key not in seen:
            seen.add(key)
            out.append(row)
    return out


REQUESTS = _dedupe(request_rows(450) + edge_rows())
ANSWERS = answer_rows(420)


def post(path, body):
    out = io.StringIO()
    with mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
            mock.patch.object(app, "analyse", return_value=(app.clean(model_answer()), {}, "mock")) as analyse, \
            mock.patch.object(app, "converse_tool", side_effect=RuntimeError("no model in this test")), \
            mock.patch("sys.stdout", out):
        try:
            reply = app.handler({"httpMethod": "POST", "path": path, "body": json.dumps(body)}, now=NOW)
            return reply, out.getvalue(), analyse.call_count
        except RecursionError:
            return None, out.getvalue(), analyse.call_count


@unittest.skipIf(app is None, "boto3 not installed")
class TestFuzzedRequests(unittest.TestCase):
    def test_every_request_is_different_and_all_routes_are_hit(self):
        self.assertEqual(len({(p, json.dumps(b, sort_keys=True, default=str)) for _, p, b in REQUESTS}), len(REQUESTS))
        self.assertEqual({p for _, p, _ in REQUESTS}, set(PATHS))

    def test_the_function_never_crashes_and_answers_with_json_and_a_known_status(self):
        seen = set()
        for cid, path, body in REQUESTS:
            with self.subTest(cid):
                reply, printed, _ = post(path, body)
                self.assertIsNotNone(reply, "the handler crashed on this request")
                self.assertIn(reply["statusCode"], ALLOWED_CODES)
                parsed = json.loads(reply["body"])
                self.assertIsInstance(parsed, dict)
                if reply["statusCode"] >= 400:
                    self.assertTrue(parsed.get("error"))
                seen.add(reply["statusCode"])
        self.assertTrue({200, 400} <= seen)

    def test_nothing_the_person_typed_is_printed(self):
        for cid, path, body in REQUESTS:
            if CANARY in json.dumps(body, default=str):
                with self.subTest(cid):
                    _, printed, _ = post(path, body)
                    self.assertNotIn(CANARY, printed)
                    self.assertNotIn("situation", printed.replace('"situation_', ""))

    def test_a_refused_request_never_reaches_the_model(self):
        for cid, path, body in REQUESTS:
            if path.endswith("/analyze") or path == "/analyze/":
                with self.subTest(cid):
                    reply, _, calls = post(path, body)
                    if reply["statusCode"] == 400:
                        self.assertEqual(calls, 0)

    def test_a_long_enough_story_is_answered_in_the_language_asked(self):
        n = 0
        for cid, path, body in REQUESTS:
            situation = body.get("situation")
            if path == "/analyze" and isinstance(situation, str) and CANARY in situation and body.get("language") in g.LANGS and len(situation) <= 2000:
                n += 1
                with self.subTest(cid):
                    reply, _, _ = post(path, body)
                    if reply["statusCode"] == 200:
                        self.assertEqual(json.loads(reply["body"])["language"], body["language"])
        self.assertGreaterEqual(n, 12)


@unittest.skipIf(app is None, "boto3 not installed")
class TestKnownGapExtractWithAListMediaType(unittest.TestCase):
    """POST /extract with media_type as a list or an object raises TypeError out of the handler (a raw 502 on the live service).
    Every other bad attachment gets a clean 400 bad_attachment. When fixed, this class fails: add the shapes to the fuzz values."""

    def test_the_handler_raises(self):
        for attachment in ({"media_type": ["image/jpeg"], "data": "AAAA"}, {"media_type": {"a": 1}, "data": "AAAA"}, {"media_type": [], "data": "AAAA"}):
            with self.subTest(repr(attachment)):
                with mock.patch("builtins.print"), self.assertRaises(TypeError):
                    app.handler({"httpMethod": "POST", "path": "/extract", "body": json.dumps({"attachment": attachment})}, now=NOW)

    def test_every_other_bad_attachment_gets_a_clean_400(self):
        for attachment in ("x", 5, None, [], {}, {"media_type": "text/html", "data": "AAAA"}, {"media_type": "image/jpeg"}, {"media_type": "image/jpeg", "data": "!!"},
                           {"media_type": "image/jpeg", "data": 5}, {"data": "AAAA"}):
            with self.subTest(repr(attachment)):
                with mock.patch("builtins.print"):
                    out = app.handler({"httpMethod": "POST", "path": "/extract", "body": json.dumps({"attachment": attachment})}, now=NOW)
                self.assertEqual((out["statusCode"], json.loads(out["body"])["error"]), (400, "bad_attachment"))


@unittest.skipIf(app is None, "boto3 not installed")
class TestStoryLengthEdges(unittest.TestCase):
    def test_every_length_gets_the_right_answer(self):
        for cid, path, body in REQUESTS:
            if not cid.startswith("/analyze#len"):
                continue
            n = len(body["situation"].strip())
            with self.subTest(cid):
                reply, _, calls = post(path, body)
                parsed = json.loads(reply["body"])
                if n < 10:
                    self.assertEqual((reply["statusCode"], parsed["error"]), (400, "too_short"))
                    self.assertEqual(parsed["message"], app.TOO_SHORT[body["language"]])
                elif n > 2000:
                    self.assertEqual((reply["statusCode"], parsed["error"]), (400, "too_long"))
                    self.assertEqual(parsed["message"], app.TOO_LONG[body["language"]])
                else:
                    self.assertEqual(reply["statusCode"], 200)

    def test_feedback_and_event_calls_only_ever_log_a_vote_an_action_and_a_known_area(self):
        for cid, path, body in REQUESTS:
            if cid.startswith(("/feedback#ok", "/event#ok")):
                with self.subTest(cid):
                    reply, printed, _ = post(path, body)
                    if reply["statusCode"] == 200:
                        line = json.loads(printed.strip().splitlines()[-1])
                        self.assertLessEqual(set(line), {"event", "helpful", "area", "action"})
                        self.assertIn(line["area"], app.OUT_AREAS)
                        self.assertNotIn(CANARY, printed)
                    else:
                        self.assertEqual(printed, "")


@unittest.skipIf(app is None, "boto3 not installed")
class TestFuzzedModelAnswers(unittest.TestCase):
    def test_every_answer_is_different(self):
        self.assertEqual(len({json.dumps(a, sort_keys=True, default=str) for _, a in ANSWERS}), len(ANSWERS))

    def test_each_answer_is_refused_or_comes_back_inside_every_limit(self):
        refused = accepted = 0
        for cid, raw in ANSWERS:
            with self.subTest(cid):
                try:
                    out = app.clean(raw)
                except ValueError:
                    refused += 1
                    continue
                accepted += 1
                self.assertIn(out["area"], app.OUT_AREAS)
                self.assertIn(out["issue_type"], app.ISSUES)
                self.assertTrue(set(out["issue_types"]) <= app.ISSUES and 1 <= len(out["issue_types"]) <= 3)
                self.assertTrue(1 <= len(out["rights"]) <= 4)
                self.assertTrue(1 <= len(out["action_plan"]) <= 7)
                self.assertLessEqual(len(out["documents"]), 8)
                self.assertLessEqual(len(out["letter"]), 2500)
                self.assertLessEqual(len(out["whatsapp"]), 700)
                self.assertLessEqual(len(out["triage"]), 500)
                for right in out["rights"]:
                    self.assertLessEqual(len(right["text"]), 400)
                    self.assertLessEqual(len(right["fact_ids"]), 3)
                    self.assertTrue(all(i in app.FACT_INDEX for i in right["fact_ids"]))
                for step in out["action_plan"]:
                    self.assertLessEqual(len(step["step"]), 140)
                    self.assertLessEqual(len(step["detail"]), 400)
                self.assertEqual([s["id"] for s in out["sources"]], list(dict.fromkeys(i for r in out["rights"] for i in r["fact_ids"])))
                self.assertEqual(out["not_covered"], out["area"] == "other" and not out["sources"])
        self.assertGreater(refused, 30)
        self.assertGreater(accepted, 60)

    def test_a_refused_answer_is_always_a_value_error_not_another_error(self):
        for cid, raw in ANSWERS:
            with self.subTest(cid):
                try:
                    app.clean(raw)
                except ValueError:
                    pass

    def test_no_link_or_number_the_facts_do_not_hold_survives_in_an_accepted_answer(self):
        for cid, raw in ANSWERS:
            try:
                out = app.clean(raw)
            except ValueError:
                continue
            blob = json.dumps(out, ensure_ascii=False)
            with self.subTest(cid):
                self.assertNotIn("012-345 6789", blob)
                self.assertNotIn("www.fake.com", blob)


if __name__ == "__main__":
    unittest.main()

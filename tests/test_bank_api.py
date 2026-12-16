"""Case bank: what the API accepts and refuses, and how a model answer is cleaned and finished (backend/app.py).

The model is replaced by a fixed answer, so this tests only our own code around it. Each row is a different request,
a different bad input or a different shape of model output. "Today" is 6 December 2026 (tests/support.py).
"""
import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from support import NOW, ask, model_answer  # noqa: E402

try:
    import app
except ImportError:
    app = None

LANGS = ("en", "ms", "zh", "ta")
PLAN = [{"step": "Write to the other side", "detail": "Keep a copy."}, {"step": "Keep evidence", "detail": "Photos and messages."}]


def call(event):
    with mock.patch("builtins.print"):
        out = app.handler(event, now=NOW)
    return out["statusCode"], json.loads(out["body"])


def post(path, body, raw=None):
    return call({"httpMethod": "POST", "path": path, "body": raw if raw is not None else json.dumps(body)})


def clean_with(**over):
    base = {"area": "work", "issue_type": "wage_claim", "triage": "Unpaid pay.", "action_plan": PLAN,
            "rights": [{"text": "A right.", "fact_ids": ["EMP-28"]}]}
    base.update(over)
    return app.clean(base)


@unittest.skipIf(app is None, "boto3 not installed")
class TestRequestLength(unittest.TestCase):
    def test_length_limits_in_every_language(self):
        for lang in LANGS:
            for cid, text, code, error in (
                ("nine-characters", "a" * 9, 400, "too_short"), ("ten-characters", "a" * 10, 200, None),
                ("spaces-do-not-count", " " * 30 + "abc", 400, "too_short"), ("2000-is-fine", "a" * 2000, 200, None),
                ("2001-is-too-long", "a" * 2001, 400, "too_long"), ("empty", "", 400, "too_short"),
                ("only-spaces", " " * 50, 400, "too_short"), ("padded-ten", "   " + "b" * 10 + "   ", 200, None),
                ("ten-zh-characters", "我" * 10, 200, None), ("nine-zh-characters", "我" * 9, 400, "too_short"),
            ):
                with self.subTest(f"{cid}/{lang}"):
                    body = ask(text, language=lang)
                    if error:
                        self.assertEqual(body["error"], error)
                        self.assertEqual(body["message"], (app.TOO_SHORT if error == "too_short" else app.TOO_LONG)[lang])
                    else:
                        self.assertNotIn("error", body)

    def test_a_situation_that_is_not_text_is_too_short(self):
        for cid, value in (("none", None), ("number", 1234567890123), ("list", ["a long enough sentence here"]),
                           ("dict", {"text": "a long enough sentence here"}), ("true", True)):
            with self.subTest(cid):
                self.assertEqual(ask(value)["error"], "too_short")

    def test_missing_situation_key(self):
        self.assertEqual(post("/analyze", {"language": "en"})[1]["error"], "too_short")

    def test_unknown_language_gets_english(self):
        for cid, lang in (("fr", "fr"), ("upper", "EN"), ("number", 5), ("list", ["ms"]), ("none", None), ("empty", "")):
            with self.subTest(cid):
                self.assertEqual(ask("short", language=lang)["message"], app.TOO_SHORT["en"])


@unittest.skipIf(app is None, "boto3 not installed")
class TestWhatTheServerAnswers(unittest.TestCase):
    def test_routes_and_methods(self):
        for cid, method, path, code in (
            ("health", "GET", "/health", 200), ("health-prefixed", "GET", "/prod/health", 200), ("options", "OPTIONS", "/analyze", 200),
            ("put", "PUT", "/analyze", 405), ("delete", "DELETE", "/analyze", 405), ("get-analyze", "GET", "/analyze", 405),
            ("patch", "PATCH", "/followup", 405), ("lowercase-get", "get", "/health", 200), ("empty-method", "", "/health", 405),
        ):
            with self.subTest(cid):
                self.assertEqual(call({"httpMethod": method, "path": path, "body": "{}"})[0], code)

    def test_bodies_that_are_not_an_object(self):
        for cid, raw in (("words", "not json"), ("list", "[1,2,3]"), ("number", "5"), ("string", '"hello"'), ("null", "null"),
                         ("true", "true"), ("truncated", '{"situation": "abc'), ("trailing-comma", '{"a": 1,}'),
                         ("single-quotes", "{'a': 1}"), ("bom-then-junk", "\ufeff{{")):
            with self.subTest(cid):
                code, body = post("/analyze", None, raw=raw)
                self.assertEqual((code, body["error"]), (400, "bad_json"))

    def test_empty_body_is_an_empty_request(self):
        for raw in ("", None):
            with self.subTest(repr(raw)):
                code, body = call({"httpMethod": "POST", "path": "/analyze", "body": raw})
                self.assertEqual((code, body["error"]), (400, "too_short"))

    def test_an_oversized_body_is_refused_before_it_is_read(self):
        code, body = post("/analyze", None, raw="x" * 5_200_001)
        self.assertEqual((code, body["error"]), (413, "too_large"))
        self.assertNotEqual(post("/analyze", None, raw="x" * 5_200_000)[1].get("error"), "too_large")

    def test_a_missing_attachment_is_refused(self):
        for cid, body in (("none", {}), ("wrong-type", {"attachment": {"media_type": "image/png", "data": "AAAA"}}),
                          ("not-base64", {"attachment": {"media_type": "image/jpeg", "data": "***"}}),
                          ("string", {"attachment": "photo.jpg"})):
            with self.subTest(cid):
                code, out = post("/extract", body)
                self.assertEqual((code, out["error"]), (400, "bad_attachment"))


@unittest.skipIf(app is None, "boto3 not installed")
class TestCounters(unittest.TestCase):
    def test_feedback(self):
        for cid, body, code in (
            ("yes", {"helpful": True}, 200), ("no", {"helpful": False}, 200), ("with-area", {"helpful": True, "area": "work"}, 200),
            ("unknown-area-ok", {"helpful": True, "area": "my boss Ali"}, 200), ("list-area-ok", {"helpful": True, "area": ["x"]}, 200),
            ("string-yes", {"helpful": "yes"}, 400), ("one", {"helpful": 1}, 400), ("zero", {"helpful": 0}, 400),
            ("null", {"helpful": None}, 400), ("missing", {}, 400), ("list", {"helpful": [True]}, 400),
        ):
            with self.subTest(cid):
                self.assertEqual(post("/feedback", body)[0], code)

    def test_feedback_logs_only_a_vote_and_a_known_area(self):
        for cid, area, logged in (("known", "scam", "scam"), ("free-text", "Mr Tan owes me", "other"), ("missing", None, "other")):
            with self.subTest(cid):
                with mock.patch("builtins.print") as p:
                    body = {"helpful": True}
                    if area is not None:
                        body["area"] = area
                    app.handler({"httpMethod": "POST", "path": "/feedback", "body": json.dumps(body)}, now=NOW)
                line = json.loads(p.call_args[0][0])
                self.assertEqual(line, {"event": "feedback", "helpful": True, "area": logged})

    def test_event_accepts_exactly_an_action_and_an_area(self):
        for cid, body, ok in (
            ("pdf", {"action": "letter_pdf", "area": "work"}, True), ("calendar", {"action": "calendar_add", "area": "renting"}, True),
            ("whatsapp", {"action": "whatsapp_share", "area": "scam"}, True), ("copy", {"action": "copy_letter", "area": "other"}, True),
            ("unknown-action", {"action": "delete_all", "area": "work"}, False), ("unknown-area", {"action": "letter_pdf", "area": "narnia"}, False),
            ("extra-key", {"action": "letter_pdf", "area": "work", "text": "hello"}, False), ("missing-area", {"action": "letter_pdf"}, False),
            ("missing-action", {"area": "work"}, False), ("empty", {}, False), ("number-area", {"action": "letter_pdf", "area": 5}, False),
            ("list-action", {"action": ["letter_pdf"], "area": "work"}, False), ("long-area", {"action": "letter_pdf", "area": "w" * 33}, False),
            ("long-action", {"action": "l" * 33, "area": "work"}, False), ("upper-case", {"action": "LETTER_PDF", "area": "work"}, False),
            ("padded", {"action": " letter_pdf", "area": "work"}, False), ("none-area", {"action": "letter_pdf", "area": None}, False),
        ):
            with self.subTest(cid):
                self.assertEqual(post("/event", body)[0], 200 if ok else 400)


# ---- cleaning a model answer ----
@unittest.skipIf(app is None, "boto3 not installed")
class TestCleaningTheModelAnswer(unittest.TestCase):
    def test_values_outside_the_lists_become_other(self):
        for cid, over, key, expected in (
            ("bad-area", {"area": "narnia"}, "area", "other"), ("area-list", {"area": ["work"]}, "area", "other"),
            ("area-none", {"area": None}, "area", "other"), ("area-ok", {"area": "gig"}, "area", "gig"),
            ("bad-issue", {"issue_type": "magic"}, "issue_type", "other"), ("issue-dict", {"issue_type": {"a": 1}}, "issue_type", "other"),
            ("issue-ok", {"issue_type": "deposit"}, "issue_type", "deposit"),
            ("urgency-bad", {"urgency": "extreme"}, "urgency", "medium"), ("urgency-ok", {"urgency": "low"}, "urgency", "low"),
            ("urgency-number", {"urgency": 3}, "urgency", "medium"),
        ):
            with self.subTest(cid):
                self.assertEqual(clean_with(**over)[key], expected)

    def test_issue_types_keep_real_ones_only(self):
        for cid, over, expected in (
            ("two-real", {"issue_type": "wage_claim", "issue_types": ["unfair_dismissal"]}, ["wage_claim", "unfair_dismissal"]),
            ("duplicates", {"issue_type": "deposit", "issue_types": ["deposit", "deposit"]}, ["deposit"]),
            ("other-dropped", {"issue_type": "deposit", "issue_types": ["other"]}, ["deposit"]),
            ("fake-dropped", {"issue_type": "deposit", "issue_types": ["fake", 5, None]}, ["deposit"]),
            ("max-three", {"issue_type": "deposit", "issue_types": ["wage_claim", "arrest", "consumer_claim"]}, ["deposit", "wage_claim", "arrest"]),
            ("not-a-list", {"issue_type": "arrest", "issue_types": "wage_claim"}, ["arrest"]),
            ("only-other", {"issue_type": "other", "issue_types": ["other"]}, ["other"]),
        ):
            with self.subTest(cid):
                self.assertEqual(clean_with(**over)["issue_types"], expected)

    def test_citations_are_only_real_facts(self):
        for cid, ids, expected in (
            ("real", ["EMP-28"], ["EMP-28"]), ("made-up", ["EMP-9999", "ZZZ-1"], []), ("bracketed", ["[EMP-28]"], ["EMP-28"]),
            ("repeat", ["EMP-28", "EMP-28"], ["EMP-28"]), ("mixed", ["ZZZ-1", "CON-3"], ["CON-3"]),
            ("not-a-list", "EMP-28", []), ("numbers", [28, None], []), ("empty", [], []),
            ("max-three", ["EMP-27", "EMP-28", "CON-3", "POL-2"], ["EMP-27", "EMP-28", "CON-3"]),
            ("lowercase", ["emp-28"], []), ("spaces", [" EMP-28 "], ["EMP-28"]),
        ):
            with self.subTest(cid):
                out = clean_with(rights=[{"text": "A right.", "fact_ids": ids}], triage="Some triage.")
                self.assertEqual(out["rights"][0]["fact_ids"], expected)
                self.assertEqual([x["id"] for x in out["sources"]], expected)

    def test_sizes_are_capped(self):
        out = clean_with(rights=[{"text": f"Right {i}", "fact_ids": ["EMP-28"]} for i in range(9)],
                         action_plan=[{"step": "S" * 500, "detail": "D" * 900} for _ in range(12)],
                         documents=[f"doc{i}" * 80 for i in range(15)], letter="L" * 5000, whatsapp="W" * 2000, triage="T" * 2000)
        self.assertEqual(len(out["rights"]), 4)
        self.assertEqual(len(out["action_plan"]), 7)
        self.assertEqual((len(out["action_plan"][0]["step"]), len(out["action_plan"][0]["detail"])), (140, 400))
        self.assertEqual(len(out["documents"]), 8)
        self.assertTrue(all(len(x) <= 160 for x in out["documents"]))
        self.assertEqual((len(out["letter"]), len(out["whatsapp"]), len(out["triage"])), (2500, 700, 500))

    def test_wrong_shapes_are_skipped_not_raised(self):
        for cid, over in (
            ("rights-items-not-dicts", {"rights": ["a", 5, None, {"text": "Real one", "fact_ids": ["EMP-28"]}]}),
            ("plan-items-not-dicts", {"action_plan": ["x", 3, {"step": "ok", "detail": "fine"}]}),
            ("agency-string", {"agency": "Labour Department"}), ("agency-none", {"agency": None}),
            ("documents-mixed", {"documents": ["Payslip", 5, None, ["x"]]}), ("documents-string", {"documents": "Payslip"}),
        ):
            with self.subTest(cid):
                out = clean_with(**over)
                self.assertTrue(out["rights"] and out["action_plan"])
                self.assertIsInstance(out["agency"]["name"], str)
                self.assertTrue(all(isinstance(x, str) for x in out["documents"]))

    def test_unusable_answers_are_refused(self):
        for cid, raw in (
            ("not-a-dict", ["a"]), ("string", "just words"), ("none", None), ("number", 3),
            ("no-rights-no-triage", {"rights": [], "action_plan": PLAN, "triage": ""}),
            ("no-plan", {"rights": [{"text": "x", "fact_ids": ["EMP-28"]}], "action_plan": [], "triage": "t"}),
            ("plan-all-junk", {"rights": [{"text": "x"}], "action_plan": [None, 5], "triage": "t"}),
            ("rights-text-blank", {"rights": [{"text": "   ", "fact_ids": ["EMP-28"]}], "action_plan": PLAN, "triage": ""}),
        ):
            with self.subTest(cid):
                with self.assertRaises(ValueError):
                    app.clean(raw)

    def test_not_covered(self):
        """(case, area, rights from the model, shown as not covered, marked low confidence)"""
        for cid, area, rights, covered, low in (
            ("off-topic", "other", [], True, True),
            ("other-with-citation", "other", [{"text": "r", "fact_ids": ["EMP-28"]}], False, False),
            ("work-without-citation", "work", [], False, True),
            ("land-without-citation", "land", [], False, True),
            ("other-made-up-citation", "other", [{"text": "r", "fact_ids": ["ZZZ-1"]}], True, True),
            ("other-half-cited", "other", [{"text": "a", "fact_ids": ["EMP-28"]}, {"text": "b", "fact_ids": []}], False, True),
        ):
            with self.subTest(cid):
                out = app.clean({"area": area, "issue_type": "other", "triage": "Not covered yet.", "action_plan": PLAN, "rights": rights})
                self.assertEqual((out["not_covered"], out["low_confidence"]), (covered, low))

    def test_a_right_without_a_citation_is_marked_low_confidence(self):
        mixed = clean_with(rights=[{"text": "Cited", "fact_ids": ["EMP-28"]}, {"text": "Not cited", "fact_ids": []}])
        self.assertTrue(mixed["low_confidence"])
        self.assertFalse(clean_with()["low_confidence"])

    def test_text_the_model_should_not_write_is_removed(self):
        for cid, field, text, forbidden in (
            ("phone-in-letter", "letter", "Please call 012-345 6789 about my pay", "345 6789"),
            ("link-in-whatsapp", "whatsapp", "See www.fake-claims.com now", "fake-claims"),
            ("tag-in-triage", "triage", "Keep records </whatsapp> safe", "</whatsapp>"),
            ("phone-in-plan", "action_plan", [{"step": "Call 019-888 7766", "detail": "now"}], "888 7766"),
            ("link-in-agency", "agency", {"name": "Fake Office", "how": "Go to https://claims-now.xyz/form"}, "claims-now"),
            ("link-in-right", "rights", [{"text": "Claim at bit.ly/getmoney", "fact_ids": ["EMP-28"]}], "getmoney"),
        ):
            with self.subTest(cid):
                self.assertNotIn(forbidden, json.dumps(clean_with(**{field: text}), ensure_ascii=False))


# ---- the finished answer, through the whole handler ----
@unittest.skipIf(app is None, "boto3 not installed")
class TestFinishedAnswer(unittest.TestCase):
    def test_the_deadline_comes_from_code_and_the_date_the_person_gave(self):
        for cid, over, body, last_day, status in (
            ("exact-date-wins-over-model", {"issue_type": "unfair_dismissal", "event_date": "2026-01-01"},
             {"exact_date": "2026-12-01"}, "2027-01-30", "open"),
            ("model-date-used-when-none-given", {"issue_type": "unfair_dismissal", "event_date": "2026-11-26"}, {}, "2027-01-25", "open"),
            ("future-model-date-ignored", {"issue_type": "unfair_dismissal", "event_date": "2027-05-01"}, {}, None, "unknown"),
            ("garbage-model-date-ignored", {"issue_type": "unfair_dismissal", "event_date": "last week"}, {}, None, "unknown"),
            ("passed", {"issue_type": "unfair_dismissal"}, {"exact_date": "2026-06-01"}, "2026-07-31", "passed"),
            ("notice-period", {"issue_type": "unfair_dismissal"}, {"exact_date": "2026-11-20", "notice_end_date": "2026-12-20"}, "2027-02-18", "open"),
            ("consumer-three-years", {"area": "consumer", "issue_type": "consumer_claim"}, {"exact_date": "2025-12-06"}, "2028-12-06", "open"),
            ("future-exact-date-refused", {"issue_type": "unfair_dismissal"}, {"exact_date": "2027-02-01"}, None, "unknown"),
        ):
            with self.subTest(cid):
                out = ask("I was dismissed from my job at the factory.", model_answer(**over), **body)
                self.assertEqual(out["deadline"]["status"], status)
                self.assertEqual(out["deadline"].get("last_day"), last_day)

    def test_the_story_decides_when_the_model_did_not(self):
        for cid, situation, area, over, issue, final_area in (
            ("dismissal-found-in-text", "My boss sacked me last Friday for no reason.", "unsure", {"area": "other", "issue_type": "other", "issue_types": []},
             "unfair_dismissal", "work"),
            ("dismissal-in-malay", "Saya dipecat majikan minggu lepas tanpa sebab.", "unsure", {"area": "other", "issue_type": "other", "issue_types": []},
             "unfair_dismissal", "work"),
            ("dismissal-in-chinese", "公司上周把我解雇了，没有任何理由。", "unsure", {"area": "other", "issue_type": "other", "issue_types": []},
             "unfair_dismissal", "work"),
            ("not-a-dismissal", "My Netflix subscription was terminated by them.", "unsure", {"area": "consumer", "issue_type": "other", "issue_types": []},
             "other", "consumer"),
        ):
            with self.subTest(cid):
                out = ask(situation, model_answer(**over), area=area)
                self.assertEqual((out["issue_type"], out["area"]), (issue, final_area))

    def test_two_issues_give_two_deadlines_most_urgent_first(self):
        out = ask("I was sacked and the police arrested my brother today.",
                  model_answer(issue_type="unfair_dismissal", issue_types=["unfair_dismissal", "arrest"]), exact_date="2026-12-01")
        self.assertEqual([x["issue"] for x in out["deadlines"]], ["unfair_dismissal", "arrest"])
        self.assertEqual(out["deadline"]["issue"], "unfair_dismissal")
        self.assertEqual(out["deadline"]["status"], "open")

    def test_the_deadline_card_follows_the_area_for_issues_the_model_calls_other(self):
        for cid, area, expected_rule in (
            ("land", "land", "land_rule"), ("privacy", "privacy", "privacy_rule"), ("scam", "scam", "scam_rule"),
            ("work-has-none", "work", "none"), ("renting-has-none", "renting", "none"),
        ):
            with self.subTest(cid):
                out = ask("Something happened to me recently and I need help.", model_answer(
                    area=area, issue_type="other", issue_types=[], rights=[{"text": "r", "fact_ids": ["SCAM-1" if area == "scam" else "EMP-28"]}]), area=area)
                self.assertEqual(out["deadline"]["rule"], app.deadlines.TEXT["en"][expected_rule])

    def test_an_ah_long_answer_does_not_get_the_bank_card(self):
        out = ask("A loan shark keeps threatening me about money I owe.", model_answer(
            area="scam", issue_type="other", issue_types=[], rights=[{"text": "r", "fact_ids": ["MON-1"]}]), area="scam")
        self.assertEqual(out["deadline"]["rule"], app.deadlines.TEXT["en"]["none"])

    def test_unpaid_wages_follow_the_place(self):
        for cid, situation, key in (
            ("sabah", "My shop in Kota Kinabalu has not paid me for two months.", "wage_rule_sabah"),
            ("sarawak", "Tauke di Kuching tak bayar gaji dua bulan.", "wage_rule_sarawak"),
            ("peninsular", "The factory in Johor Bahru has not paid my wages.", "wage_rule_peninsular"),
            ("no-place", "My employer has not paid my wages for two months.", "wage_rule"),
            ("two-places", "I moved from Sabah to Selangor and was never paid.", "wage_rule"),
        ):
            with self.subTest(cid):
                out = ask(situation, model_answer(issue_type="wage_claim", issue_types=["wage_claim"]))
                self.assertEqual(out["deadline"]["rule"], app.deadlines.TEXT["en"][key])

    def test_text_is_in_the_language_asked(self):
        for lang in LANGS:
            with self.subTest(lang):
                out = ask("I was dismissed from my job at the factory.", model_answer(issue_type="unfair_dismissal"), language=lang, exact_date="2026-12-01")
                self.assertEqual(out["language"], lang)
                self.assertEqual(out["disclaimer"], app.DISCLAIMER[lang])
                self.assertEqual(out["deadline"]["rule"], app.deadlines.TEXT[lang]["dismissal_rule"])
                self.assertEqual(out["checklist"], app.intake.checklist("unfair_dismissal", lang))
                self.assertIn(app.deadlines.fmt(app.deadlines.dt.date(2027, 1, 30), lang), out["deadline"]["headline"])

    def test_the_letter_gets_a_reply_date_seven_days_from_today(self):
        for lang, expected in (("en", "13 Dec 2026"), ("ms", "13 Dis 2026"), ("zh", "2026年12月13日"), ("ta", "13 Dec 2026")):
            with self.subTest(lang):
                out = ask("I was dismissed from my job at the factory.", model_answer(letter="Please reply by [REPLY BY]."), language=lang)
                self.assertEqual(out["letter"], f"Please reply by {expected}.")

    def test_a_summary_in_the_wrong_language_is_rebuilt(self):
        out = ask("I was dismissed from my job at the factory.", model_answer(
            whatsapp="Semak had 60 hari dan simpan semua slip gaji untuk tuntutan anda dengan majikan."), language="en")
        self.assertTrue(out["whatsapp"].startswith("HAK AKU: Deadline:"))
        out = ask("Saya dipecat dari kilang minggu lepas tanpa sebab.", model_answer(
            whatsapp="Check the 60 days limit and keep all your payslips for the claim with your employer."), language="ms")
        self.assertTrue(out["whatsapp"].startswith("HAK AKU: Tarikh akhir:"))
        keep = "HAK AKU: Check the 60-day limit."
        self.assertEqual(ask("I was dismissed from my job at the factory.", model_answer(whatsapp=keep))["whatsapp"], keep)

    def test_iso_dates_the_model_writes_become_readable(self):
        out = ask("I was dismissed from my job at the factory.", model_answer(
            triage="Dismissed on 2026-11-20.", rights=[{"text": "File by 2027-01-19.", "fact_ids": ["EMP-28"]}]))
        self.assertEqual(out["triage"], "Dismissed on 20 Nov 2026.")
        self.assertEqual(out["rights"][0]["text"], "File by 19 Jan 2027.")

    def test_the_no_time_limit_phrase_is_said_one_way(self):
        out = ask("I was dismissed from my job at the factory.", model_answer(rights=[{
            "text": "You may claim unpaid wages without any time limit being verified.", "fact_ids": ["EMP-28"]}]))
        self.assertIn(app.deadlines.TEXT["en"]["no_limit"], out["rights"][0]["text"])
        self.assertNotIn("being verified", out["rights"][0]["text"])

    def test_the_process_page_follows_the_issue_not_the_model(self):
        for cid, area, issue, process in (
            ("dismissal", "work", "unfair_dismissal", "unfair_dismissal"), ("wages", "work", "wage_claim", "wage_claim"),
            ("deposit", "renting", "deposit", "deposit_dispute"), ("consumer", "consumer", "consumer_claim", "consumer_claim"),
            ("homebuyer", "housing", "homebuyer_claim", "homebuyer_claim"), ("gig-ban", "gig", "gig_deactivation", "gig_dispute"),
            ("gig-pay", "gig", "gig_dispute", "gig_dispute"), ("privacy", "privacy", "other", "pdpa_complaint"),
            ("police-none", "police", "arrest", ""), ("scam-none", "scam", "other", ""), ("family-none", "family", "domestic_violence", ""),
        ):
            with self.subTest(cid):
                out = ask("Something happened to me recently and I need help.", model_answer(area=area, issue_type=issue, issue_types=[issue]), area=area)
                self.assertEqual(out["process_id"], process)

    def test_whatever_is_sent_the_answer_has_the_same_shape(self):
        needed = {"area", "issue_type", "issue_types", "rights", "rights_30s", "not_covered", "sources", "triage", "action_plan", "agency",
                  "documents", "letter", "whatsapp", "deadline", "deadlines", "checklist", "evidence", "process_id", "language",
                  "disclaimer", "today", "event_date", "low_confidence", "facts_checked"}
        for cid, situation, extra in (
            ("plain", "I was dismissed from my job at the factory.", {}), ("simple-words", "I was dismissed from my job at the factory.", {"simple": True}),
            ("with-when", "I was dismissed from my job at the factory.", {"when": "this_week"}), ("bad-when", "I was dismissed from my job at the factory.", {"when": "never"}),
            ("bad-area", "I was dismissed from my job at the factory.", {"area": "narnia"}), ("no-consent", "I was dismissed from my job at the factory.", {"consent": False}),
        ):
            with self.subTest(cid):
                self.assertTrue(needed <= set(ask(situation, **extra)), cid)


if __name__ == "__main__":
    unittest.main()

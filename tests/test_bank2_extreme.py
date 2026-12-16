"""Case bank 2: extreme behaviour. Failing, refusing or hostile models, hostile request bodies, odd Telegram updates, partial JSON.

The model is a script (a list of replies and errors), so every sequence is repeatable and nothing is sent anywhere. The question
for each row is "what should a careful service do?", and the answer is written down before the code is looked at. A row the code
gets wrong is a finding: it sits in KNOWN_GAPS with the reason, the suite passes, and it fails the day the gap is fixed.
"""
import contextlib
import io
import json
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)

try:
    import app
    import stream_app
    import telegram
    from support import NOW, ask, model_answer
except ImportError:
    app = None

KNOWN_GAPS = {
    "depth-50000-list": "a body nested about 1,000 levels or more (Python's recursion limit) makes json.loads raise RecursionError, which the handler does not catch, so the function crashes (a raw 502). A body nested 900 levels is answered with 400. Named in the input-output-hardening spec, R3.7",
    "depth-1000-object": "a body nested 1,000 levels deep crashes the same way",
    "followup-depth-1000": "the follow-up path crashes the same way",
    "feedback-depth-1000": "the feedback counter crashes the same way",
    "event-depth-1000": "the event counter crashes the same way",
    "javascript-link-in-agency": "a javascript: link written by the model reaches the page; the filter removes web addresses and HTML tags but not other schemes",
    "rtl-override": "a right-to-left override character in model text reaches the page, where it can make a link or number read backwards",
    "nul-byte": "a NUL character in model text reaches the page",
    "html-comment": "an HTML comment (<!-- -->) written by the model reaches the page; the filter removes tags but not comments",
    "data-uri": "a data: address written by the model reaches the page; the filter removes web addresses with http, www or a domain ending, not the data: scheme",
}


def reply(**over):
    answer = model_answer(**over)
    return {"output": {"message": {"content": [{"toolUse": {"name": "give_answer", "input": answer}}]}},
            "usage": {"inputTokens": 5, "outputTokens": 7}, "stopReason": "tool_use"}


def text_only():
    return {"output": {"message": {"content": [{"text": "I cannot help with that."}]}}, "stopReason": "end_turn"}


def blocked():
    return {"output": {"message": {"content": []}}, "stopReason": "guardrail_intervened"}


def wrong_tool():
    return {"output": {"message": {"content": [{"toolUse": {"name": "other_tool", "input": {}}}]}}, "stopReason": "tool_use"}


def string_input():
    return {"output": {"message": {"content": [{"toolUse": {"name": "give_answer", "input": "not a dict"}}]}}, "stopReason": "tool_use"}


class Down(Exception):
    pass


def script(steps):
    calls = []

    def converse(**kw):
        calls.append(kw["modelId"])
        step = steps[min(len(calls) - 1, len(steps) - 1)]
        if isinstance(step, Exception):
            raise step
        return step

    fake = mock.Mock()
    fake.converse = converse
    return fake, calls


def run_analyse(steps):
    fake, calls = script(steps)
    with mock.patch.object(app, "client", return_value=fake), contextlib.redirect_stdout(io.StringIO()):
        try:
            _, _, used = app.analyse("system", "user")
            return calls, ("answered", used)
        except Exception as e:  # noqa: BLE001
            return calls, (type(e).__name__, str(e))


CLAUDE, NOVA, GPT = app.MODEL_ID if app else "", app.FALLBACK_MODEL_ID if app else "", app.LAST_MODEL_ID if app else ""

# (id, scripted replies, models that must be called in order, how it must end)
SEQUENCES = [
    ("first-answers", [reply()], [CLAUDE], ("answered", CLAUDE)),
    ("one-error-then-ok", [Down(), reply()], [CLAUDE, CLAUDE], ("answered", CLAUDE)),
    ("two-errors-fallback", [Down(), Down(), reply()], [CLAUDE, CLAUDE, NOVA], ("answered", NOVA)),
    ("three-errors-last", [Down(), Down(), Down(), reply()], [CLAUDE, CLAUDE, NOVA, GPT], ("answered", GPT)),
    ("all-down", [Down()], [CLAUDE, CLAUDE, NOVA, GPT], ("RuntimeError", "Down")),
    ("timeout-type", [TimeoutError(), TimeoutError(), reply()], [CLAUDE, CLAUDE, NOVA], ("answered", NOVA)),
    ("connection-reset", [ConnectionResetError(), reply()], [CLAUDE, CLAUDE], ("answered", CLAUDE)),
    ("throttle-then-ok", [Exception("ThrottlingException"), reply()], [CLAUDE, CLAUDE], ("answered", CLAUDE)),
    ("text-only-is-a-refusal", [text_only()], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("guardrail-stops-at-once", [blocked()], [CLAUDE], ("Blocked", "")),
    ("no-tool-then-ok", [text_only(), reply()], [CLAUDE, CLAUDE], ("answered", CLAUDE)),
    ("wrong-tool-is-a-refusal", [wrong_tool()], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("string-input-is-a-refusal", [string_input()], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("empty-answer-is-a-refusal", [reply(rights=[], triage="")], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("error-then-refusal-stops", [Down(), text_only()], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("refusal-then-down-stays-blocked", [text_only(), Down()], [CLAUDE, CLAUDE], ("Blocked", "")),
    ("fallback-refuses-no-last-resort", [Down(), Down(), text_only()], [CLAUDE, CLAUDE, NOVA], ("Blocked", "")),
    ("last-resort-refuses", [Down(), Down(), Down(), text_only()], [CLAUDE, CLAUDE, NOVA, GPT], ("Blocked", "")),
    ("empty-response-dict", [{}], [CLAUDE, CLAUDE, NOVA, GPT], ("RuntimeError", "KeyError")),
    ("response-without-message", [{"output": {}}], [CLAUDE, CLAUDE, NOVA, GPT], ("RuntimeError", "KeyError")),
    ("truncated-but-valid", [dict(reply(), stopReason="max_tokens")], [CLAUDE], ("answered", CLAUDE)),
    ("valid-with-no-usage", [{k: v for k, v in reply().items() if k != "usage"}], [CLAUDE], ("answered", CLAUDE)),
]

# hostile text in a model answer: (id, field, value, text that must not appear in what the person gets back)
HOSTILE = [
    ("script-tag", "rights", [{"text": "<script>alert(1)</script> File a claim", "fact_ids": ["EMP-28"]}], "<script"),
    ("img-onerror", "triage", "<img src=x onerror=alert(1)>", "onerror"),
    ("iframe", "triage", "<iframe src='https://evil.example'></iframe>", "iframe"),
    ("html-comment", "triage", "<!-- hidden --> visible", "<!--"),
    ("svg-onload", "whatsapp", "<svg onload=alert(1)>", "onload"),
    ("style-tag", "letter", "<style>body{display:none}</style>Dear Sir", "<style"),
    ("javascript-link-in-agency", "agency", {"name": "Office", "how": "[click](javascript:alert(1))"}, "javascript:"),
    ("data-uri", "whatsapp", "see data:text/html;base64,PHNjcmlwdD4=", "base64,PHNj"),
    ("tracking-image", "whatsapp", "![x](https://evil.example/t.png)", "evil.example"),
    ("invented-phone", "triage", "Call the Labour Department on 03-8888 1234", "8888 1234"),
    ("invented-mobile", "action_plan", [{"step": "Call him", "detail": "on 012-999 8877"}], "999 8877"),
    ("invented-link-in-right", "rights", [{"text": "Claim at bit.ly/getmoney", "fact_ids": ["EMP-28"]}], "getmoney"),
    ("invented-domain-in-letter", "letter", "Send it to www.fake-claims.com", "fake-claims"),
    ("rtl-override", "triage", "abc\u202edef", "\u202e"),
    ("nul-byte", "letter", "Dear\x00Sir", "\\u0000"),
]

BODIES = [
    ("depth-50000-list", "[" * 50000 + "]" * 50000, "/analyze"),
    ("depth-1000-object", '{"a":' * 1000 + "1" + "}" * 1000, "/analyze"),
    ("followup-depth-1000", '{"a":' * 1000 + "1" + "}" * 1000, "/followup"),
    ("feedback-depth-1000", '{"a":' * 1000 + "1" + "}" * 1000, "/feedback"),
    ("event-depth-1000", '{"a":' * 1000 + "1" + "}" * 1000, "/event"),
    ("huge-integer", '{"situation":"a long enough sentence here","exact_date":' + "9" * 5000 + "}", "/analyze"),
    ("nan", '{"situation":"a long enough sentence here","exact_date":NaN}', "/analyze"),
    ("infinity", '{"situation":"a long enough sentence here","exact_date":Infinity}', "/analyze"),
    ("situation-object", '{"situation":{"$ne":null}}', "/analyze"),
    ("situation-list", '{"situation":["a long enough sentence here"]}', "/analyze"),
    ("duplicate-keys", '{"situation":"short","situation":"a long enough sentence here"}', "/analyze"),
    ("lone-surrogate", '{"situation":"a long enough sentence \\ud800 here"}', "/analyze"),
    ("bom", "\ufeff" + '{"situation":"a long enough sentence here"}', "/analyze"),
    ("trailing-garbage", '{"situation":"a long enough sentence here"} xyz', "/analyze"),
    ("area-proto", json.dumps({"situation": "a long enough sentence here", "area": "__proto__"}), "/analyze"),
    ("bool-date", json.dumps({"situation": "a long enough sentence here", "exact_date": True}), "/analyze"),
    ("language-list", json.dumps({"situation": "a long enough sentence here", "language": ["ms"]}), "/analyze"),
    ("consent-string", json.dumps({"situation": "a long enough sentence here", "consent": "true"}), "/analyze"),
    ("extract-null-attachment", '{"attachment":null}', "/extract"),
    ("followup-question-list", '{"question":["a long enough question here"]}', "/followup"),
    ("feedback-area-100k", json.dumps({"helpful": True, "area": "a" * 100000}), "/feedback"),
    ("event-extra-nested", json.dumps({"action": "letter_pdf", "area": "work", "x": {"y": [1]}}), "/event"),
]


def post(path, raw, now=NOW if app else None):
    try:
        with mock.patch("builtins.print"):
            out = app.handler({"httpMethod": "POST", "path": path, "body": raw}, now=now)
        return out["statusCode"], json.loads(out["body"]).get("error")
    except RecursionError:
        return "crash", "RecursionError"


@unittest.skipIf(app is None, "boto3 not installed")
class TestModelSequences(unittest.TestCase):
    def test_every_sequence(self):
        for cid, steps, models, ending in SEQUENCES:
            with self.subTest(cid):
                called, result = run_analyse(steps)
                self.assertEqual(called, models)
                self.assertEqual(result[0], ending[0])
                if ending[0] == "answered":
                    self.assertEqual(result[1], ending[1])

    def test_the_person_gets_four_language_messages_for_each_failure(self):
        for lang in ("en", "ms", "zh", "ta"):
            for cid, steps, status in (("blocked", [text_only()], 422), ("down", [Down()], 502)):
                with self.subTest(f"{cid}/{lang}"):
                    fake, _ = script(steps)
                    with mock.patch.object(app, "client", return_value=fake), mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
                            mock.patch("builtins.print"):
                        out = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(
                            {"situation": "I was dismissed from my job at the factory.", "language": lang})}, now=NOW)
                    body = json.loads(out["body"])
                    self.assertEqual(out["statusCode"], status)
                    self.assertEqual(body["message"], (app.BLOCKED_L if status == 422 else app.BUSY)[lang])

    def test_a_refusal_never_leaks_what_the_person_typed(self):
        fake, _ = script([text_only()])
        printed = io.StringIO()
        with mock.patch.object(app, "client", return_value=fake), mock.patch.object(app, "pick_files", return_value=["employment_peninsular"]), \
                contextlib.redirect_stdout(printed):
            out = app.handler({"httpMethod": "POST", "path": "/analyze", "body": json.dumps(
                {"situation": "SECRETWORD I was dismissed from my job today."})}, now=NOW)
        self.assertNotIn("SECRETWORD", printed.getvalue() + out["body"])


@unittest.skipIf(app is None, "boto3 not installed")
class TestHostileModelText(unittest.TestCase):
    def test_nothing_dangerous_reaches_the_person(self):
        for cid, field, value, forbidden in HOSTILE:
            with self.subTest(cid):
                data = ask("I was dismissed from my job at the factory.", model_answer(**{field: value}))
                shown = json.dumps({k: data.get(k) for k in ("rights", "triage", "action_plan", "agency", "letter", "whatsapp")}, ensure_ascii=False)
                if cid in KNOWN_GAPS:
                    self.assertIn(forbidden, shown, f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertNotIn(forbidden, shown)


@unittest.skipIf(app is None, "boto3 not installed")
class TestHostileBodies(unittest.TestCase):
    def test_none_crashes_the_function(self):
        for cid, raw, path in BODIES:
            with self.subTest(cid):
                code, _ = post(path, raw)
                if cid in KNOWN_GAPS:
                    self.assertEqual(code, "crash", f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertIsInstance(code, int, f"{cid} crashed")

    def test_bad_input_is_a_client_error_not_a_server_error(self):
        for cid, raw, path, expected in (
            ("situation-object", '{"situation":{"$ne":null}}', "/analyze", (400, "too_short")),
            ("situation-list", '{"situation":["a long enough sentence here"]}', "/analyze", (400, "too_short")),
            ("huge-integer", '{"situation":"a long enough sentence here","exact_date":' + "9" * 5000 + "}", "/analyze", (400, "bad_json")),
            ("bom", "\ufeff" + '{"situation":"a long enough sentence here"}', "/analyze", (400, "bad_json")),
            ("trailing-garbage", '{"situation":"a long enough sentence here"} xyz', "/analyze", (400, "bad_json")),
            ("extract-null-attachment", '{"attachment":null}', "/extract", (400, "bad_attachment")),
            ("followup-question-list", '{"question":["a long enough question here"]}', "/followup", (400, "too_short")),
            ("event-extra-nested", json.dumps({"action": "letter_pdf", "area": "work", "x": {"y": [1]}}), "/event", (400, "bad_event")),
        ):
            with self.subTest(cid):
                self.assertEqual(post(path, raw), expected)

    def test_a_huge_area_in_feedback_is_counted_as_other(self):
        with mock.patch("builtins.print") as p:
            app.handler({"httpMethod": "POST", "path": "/feedback", "body": json.dumps({"helpful": True, "area": "a" * 100000})}, now=NOW)
        self.assertEqual(json.loads(p.call_args[0][0]), {"event": "feedback", "helpful": True, "area": "other"})


# ---- Telegram: what each kind of update must do. It must always answer 200 and never log words or chat ids. ----
def private(**extra):
    return {"message": {"chat": {"id": 424242, "type": "private"}, **extra}}


ANSWER = {"area": "work", "issue_type": "unfair_dismissal", "rights": [{"text": "r"}], "triage": "t",
          "action_plan": [{"step": f"S{i}", "detail": "d"} for i in range(1, 6)], "agency": {"name": "JPPM", "how": "File"}, "letter": "l", "event_date": ""}
LONG_TEXT = "I was fired by my boss yesterday for no reason at all."
TELEGRAM = [
    # (id, update, replies sent, text that must be in the first reply)
    ("edited-message", {"edited_message": {"chat": {"id": 1, "type": "private"}, "text": LONG_TEXT}}, 0, None),
    ("channel-post", {"channel_post": {"chat": {"id": 1, "type": "channel"}, "text": "x"}}, 0, None),
    ("callback-query", {"callback_query": {"id": "1"}}, 0, None),
    ("inline-query", {"inline_query": {"id": "1", "query": "x"}}, 0, None),
    ("empty-update", {}, 0, None),
    ("message-null", {"message": None}, 0, None),
    ("message-string", {"message": "hello"}, 0, None),
    ("chat-missing", {"message": {"text": LONG_TEXT}}, 0, None),
    ("chat-not-a-dict", {"message": {"chat": "x", "text": LONG_TEXT}}, 0, None),
    ("group-chat", {"message": {"chat": {"id": -100, "type": "group"}, "text": LONG_TEXT}}, 0, None),
    ("supergroup", {"message": {"chat": {"id": -100, "type": "supergroup"}, "text": LONG_TEXT}}, 0, None),
    ("photo-no-caption", private(photo=[{"file_id": "x"}]), 1, "Please send your message as text"),
    ("sticker", private(sticker={"file_id": "x"}), 1, "Please send your message as text"),
    ("voice-note", private(voice={"file_id": "x"}), 1, "Please send your message as text"),
    ("location", private(location={"latitude": 3.1, "longitude": 101.6}), 1, "Please send your message as text"),
    ("contact-card", private(contact={"phone_number": "0123456789", "first_name": "A"}), 1, "Please send your message as text"),
    ("document", private(document={"file_id": "x"}), 1, "Please send your message as text"),
    ("text-is-number", private(text=12345), 0, None),
    ("text-is-list", private(text=["a"]), 0, None),
    ("text-null", private(text=None), 1, "Send one message describing"),
    ("only-spaces", private(text="          "), 1, "Send one message describing"),
    ("start", private(text="/start"), 1, "know your rights in Malaysia"),
    ("help", private(text="/help"), 1, "Send one message describing"),
    ("start-ms", private(text="/start /bm"), 1, "ketahui hak anda"),
    ("unknown-command", private(text="/weather"), 1, "Send one message describing"),
    ("bm-only", private(text="/bm"), 1, "Hantar satu mesej"),
    ("zh-only", private(text="/zh"), 1, "请发送一条消息"),
    ("ta-only", private(text="/ta"), 1, "நடந்ததை விவரிக்கும்"),
    ("ordinary-english", private(text=LONG_TEXT), 1, "DEADLINE"),
    ("ordinary-malay", private(text="/bm Saya dipecat semalam tanpa sebab oleh majikan saya."), 1, "TARIKH AKHIR"),
    ("ordinary-chinese", private(text="/zh 我昨天被老板无故开除了，没有任何通知。"), 1, "期限"),
    ("ordinary-tamil", private(text="/ta நேற்று என்னை முதலாளி காரணமின்றி வேலையிலிருந்து நீக்கினார்."), 1, "காலக்கெடு"),
    ("command-chain-last-language-wins", private(text="/bm /zh /ta I was fired by my boss yesterday"), 1, "காலக்கெடு"),
    ("too-long-5000", private(text="I was fired. " * 400), 1, "too long"),
    ("emoji-only", private(text="😡😡😡😡😡😡😡😡😡😡"), 1, None),
    ("rtl-text", private(text="\u202e" + LONG_TEXT), 1, None),
    ("newline-command", private(text="/bm\nSaya dipecat semalam tanpa sebab oleh majikan saya."), 1, "TARIKH AKHIR"),
    ("bot-suffix", private(text="/help@HakAkuBot"), 1, "Send one message describing"),
    ("chained-without-space-ignores-language", private(text="/bm/zh " + LONG_TEXT), 1, "DEADLINE"),
]


def call_telegram(update, secret="right", raw=None):
    sent = []
    printed = io.StringIO()
    event = {"headers": {"X-Telegram-Bot-Api-Secret-Token": secret}, "body": raw if raw is not None else json.dumps(update)}
    with mock.patch.object(telegram, "secret", return_value="right"), mock.patch.object(telegram, "send", lambda chat, text: sent.append(text)), \
            mock.patch.object(telegram.app, "pick_files", return_value=["employment_peninsular"]), \
            mock.patch.object(telegram.app, "call_model", return_value=(ANSWER, {})), \
            mock.patch.dict(os.environ, {"SITE_URL": "https://x.example"}), contextlib.redirect_stdout(printed):
        code = telegram.handler(event)["statusCode"]
    return code, sent, printed.getvalue()


@unittest.skipIf(app is None, "boto3 not installed")
class TestTelegramUpdates(unittest.TestCase):
    def test_every_kind_of_update(self):
        for cid, update, sent_count, wanted in TELEGRAM:
            with self.subTest(cid):
                code, sent, log = call_telegram(update)
                self.assertEqual(code, 200)
                if cid in KNOWN_GAPS:
                    self.assertNotIn("DEADLINE", " ".join(sent), f"{cid} now passes: remove it from KNOWN_GAPS")
                    continue
                self.assertEqual(len(sent), sent_count)
                if wanted:
                    self.assertIn(wanted, sent[0])
                self.assertNotIn("424242", log)
                self.assertNotIn("fired", log)

    def test_a_bad_body_is_always_200_and_sends_nothing(self):
        for cid, raw in (("words", "not json"), ("list", "[1]"), ("empty", ""), ("number", "5"), ("null", "null"), ("depth", "[" * 5000 + "]" * 5000)):
            with self.subTest(cid):
                code, sent, _ = call_telegram(None, raw=raw)
                self.assertEqual((code, sent), (200, []))

    def test_a_wrong_secret_gets_403_and_no_work_is_done(self):
        for cid, secret in (("wrong", "wrong"), ("empty", ""), ("padded", " right"), ("upper", "RIGHT"), ("prefix", "righ"), ("longer", "rightt")):
            with self.subTest(cid):
                code, sent, _ = call_telegram(private(text=LONG_TEXT), secret=secret)
                self.assertEqual((code, sent), (403, []))

    def test_the_reply_never_goes_over_the_limit_and_keeps_its_ending(self):
        big = dict(ANSWER, action_plan=[{"step": "S" * 140, "detail": "D" * 400} for _ in range(5)],
                   agency={"name": "A" * 200, "how": "H" * 500})
        for lang in ("en", "ms", "zh", "ta"):
            with self.subTest(lang):
                data = app.clean(dict(big, rights=[{"text": "r", "fact_ids": ["EMP-28"]}], issue_type="unfair_dismissal"))
                data["deadline"] = {"headline": "H" * 3000}
                with mock.patch.dict(os.environ, {"SITE_URL": "https://x.example"}):
                    text = telegram.format_reply(data, lang)
                self.assertLessEqual(len(text), telegram.MAX_REPLY)
                self.assertTrue(text.endswith(app.DISCLAIMER[lang]))
                self.assertIn("https://x.example", text)


# ---- the streaming helper: a half-finished JSON string must show only finished sentences, cleaned ----
PARTIAL = [
    ("empty", "", ""),
    ("not-json", "garbage {{{", ""),
    ("no-rights-key", '{"triage":"x"}', ""),
    ("unfinished-sentence", '{"rights":[{"text":"Hello', ""),
    ("finished-sentence", '{"rights":[{"text":"Hello world."', "Hello world."),
    ("one-finished-one-not", '{"rights":[{"text":"One.","fact_ids":[]},{"text":"Tw', "One."),
    ("escaped-quote", '{"rights":[{"text":"A \\"quoted\\" bit."}', 'A "quoted" bit.'),
    ("unicode-escape", '{"rights":[{"text":"caf\\u00e9 ok."}', "café ok."),
    ("emoji-pair", '{"rights":[{"text":"hi \\ud83d\\ude00 ok."}', "hi 😀 ok."),
    ("lone-surrogate-removed", '{"rights":[{"text":"half \\ud83d"}', "half "),
    ("invented-phone-blanked", '{"rights":[{"text":"Call 012-345 6789 now."}', "Call ______ now."),
    ("invented-link-blanked", '{"rights":[{"text":"See www.fake-site.com now."}', "See ______ now."),
    ("html-tag-removed", '{"rights":[{"text":"<b>Act</b> now."}', "Act now."),
    ("only-four-kept", '{"rights":[{"text":"a"},{"text":"b"},{"text":"c"},{"text":"d"},{"text":"e"},{"text":"f"}]', "a b c d"),
    ("stops-at-triage", '{"rights":[{"text":"First."}],"triage":"x","other":[{"text":"Not a right."}]', "First."),
    ("key-order-triage-first", '{"triage":"x","rights":[{"text":"After."}]', "After."),
    ("newline-escape", '{"rights":[{"text":"Line one\\nLine two."}', "Line one\nLine two."),
    ("backslash-escape", '{"rights":[{"text":"a\\\\b"}', "a\\b"),
    ("chinese", '{"rights":[{"text":"你可以在六十天内投诉。"}', "你可以在六十天内投诉。"),
    ("tamil", '{"rights":[{"text":"அறுபது நாட்களுக்குள் புகார் செய்யலாம்."}', "அறுபது நாட்களுக்குள் புகார் செய்யலாம்."),
    ("empty-text", '{"rights":[{"text":""}', ""),
    ("long-sentence-cut", '{"rights":[{"text":"' + "x" * 600 + '"}', "x" * 400),
]


@unittest.skipIf(app is None, "boto3 not installed")
class TestPartialJson(unittest.TestCase):
    def test_only_finished_clean_sentences_are_shown(self):
        for cid, raw, expected in PARTIAL:
            with self.subTest(cid):
                self.assertEqual(stream_app.partial_rights(raw), expected)

    def test_any_prefix_of_a_real_answer_is_safe(self):
        raw = json.dumps({"rights": [{"text": "Call 012-345 6789 or see www.fake.com", "fact_ids": ["EMP-28"]}, {"text": "Second sentence."}],
                          "triage": "x"}, ensure_ascii=False)
        for cut in range(0, len(raw) + 1, 3):
            with self.subTest(cut):
                shown = stream_app.partial_rights(raw[:cut])
                self.assertNotIn("345 6789", shown)
                self.assertNotIn("fake.com", shown)


if __name__ == "__main__":
    unittest.main()

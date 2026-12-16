"""Every user-facing string that has English and Malay also has Chinese (zh) and Tamil (ta)."""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))
LANGS = ("en", "ms", "zh", "ta")


def load(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return json.load(f)


class TestDataFiles(unittest.TestCase):
    def test_every_process_has_all_four_languages(self):
        for p in load("backend", "data", "processes.json"):
            for lang in LANGS:
                self.assertTrue(p["name_" + lang], p["id"] + " name " + lang)
                self.assertEqual(bool(p["note_" + lang]), bool(p["note_en"]), p["id"] + " note " + lang)
            for s in p["stages"]:
                for lang in LANGS:
                    self.assertTrue(s["name_" + lang], p["id"] + " stage " + lang)
                    self.assertEqual(len(s["what_to_bring"][lang]), len(s["what_to_bring"]["en"]), p["id"])

    def test_numbers_in_a_translation_match_the_english(self):
        """A deadline or amount must not change in translation."""
        def numbers(text):
            return sorted(re.findall(r"\d+(?:,\d{3})*", text))
        for p in load("backend", "data", "processes.json"):
            texts = [("name", p)] + [("note", p)] + [("name", s) for s in p["stages"]]
            for key, obj in texts:
                for lang in ("zh", "ta"):
                    self.assertEqual(numbers(obj[key + "_" + lang]), numbers(obj[key + "_en"]), (p["id"], key, lang))

    def test_checklists_have_all_four_languages(self):
        for key, items in load("backend", "data", "checklists.json").items():
            for item in items:
                self.assertEqual(set(item), set(LANGS), key)
                self.assertTrue(all(item[lang] for lang in LANGS), key)


class TestBackendStrings(unittest.TestCase):
    def test_messages_and_questions_have_all_four_languages(self):
        try:
            import app
            import intake
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        for name in ("TOO_SHORT", "BUSY", "DISCLAIMER"):
            self.assertEqual(set(getattr(app, name)), set(LANGS), name)
        self.assertEqual(set(app.LANG_NAME), set(LANGS))
        for key, q in intake.QUESTIONS.items():
            self.assertEqual(set(q), set(LANGS), key)

    def test_telegram_has_all_four_languages_and_commands(self):
        try:
            import telegram
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        keys = set(telegram.TEXT["en"])
        for lang in LANGS:
            self.assertEqual(set(telegram.TEXT[lang]), keys, lang)
        self.assertEqual(telegram.parse("/zh 我被解雇了"), ("", "zh", "我被解雇了"))
        self.assertEqual(telegram.parse("/ta\nhello"), ("", "ta", "hello"))
        self.assertEqual(telegram.parse("/bm Saya dipecat"), ("", "ms", "Saya dipecat"))
        self.assertEqual(telegram.parse("/help@HakAkuBot"), ("/help", "en", ""))

    def test_telegram_start_in_chinese_has_only_chinese_and_the_disclaimer(self):
        try:
            import telegram
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        reply = telegram.reply_for({"text": "/zh /start", "chat": {"id": 1, "type": "private"}})
        self.assertIn(telegram.app.DISCLAIMER["zh"], reply)
        self.assertNotIn("not legal advice", reply)
        self.assertNotIn("bukan nasihat guaman", reply)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestPageStrings(unittest.TestCase):
    def test_every_ui_string_exists_in_all_four_languages(self):
        with open(os.path.join(ROOT, "frontend", "index.html"), encoding="utf-8") as f:
            html = f.read()
        m = re.search(r"var UI = \{.*?\n\};", html, re.S)
        self.assertTrue(m, "UI dictionary not found")
        script = (m.group(0) + "\nfunction flat(o,p){var r=[];Object.keys(o).forEach(function(k){var v=o[k];"
                  "if(v&&typeof v==='object'&&!Array.isArray(v))r=r.concat(flat(v,p+k+'.'));else r.push(p+k)});return r}\n"
                  "var out={};['en','ms','zh','ta'].forEach(function(l){out[l]=flat(UI[l],'')});"
                  "console.log(JSON.stringify(out));")
        run = subprocess.run(["node"], input=script, capture_output=True, encoding="utf-8", timeout=60, check=True)
        keys = json.loads(run.stdout)
        for lang in ("ms", "zh", "ta"):
            self.assertEqual(sorted(set(keys["en"]) - set(keys[lang])), [], lang + " is missing strings")
            self.assertEqual(sorted(set(keys[lang]) - set(keys["en"])), [], lang + " has extra strings")


if __name__ == "__main__":
    unittest.main()

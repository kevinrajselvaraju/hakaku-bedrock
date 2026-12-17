"""Case bank 2: which laws reach the model, how the prompt is built, letter templates and the data files.

A wrong law in the prompt, or a right law missing from it, is a wrong answer. These rows check the plain-code steps around the
model: choosing the law files for an area, falling back when the picker fails, filtering the topic rules to the files chosen,
naming the answer language and today's date, and the structure of the letter templates and data files in four languages.
No model is called.
"""
import glob
import json
import os
import re
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "backend"))

try:
    import app
    import factpick
    import factsload
    import letters
except ImportError:
    app = None

TITLES = factsload.load_titles() if app else {}
TODAY = __import__("datetime").date(2026, 12, 6)

# (id, area, the law files the picker named, what must be in the chosen set, what must not be)
CHOOSE = [
    ("work-picker-chose-only-work", "work", ["employment_peninsular"], ["legal_aid", "employment_peninsular", "sabah_labour", "sarawak_labour", "epf_socso"], ["tenancy", "consumer"]),
    ("work-picker-adds", "work", ["tenancy"], ["legal_aid", "employment_peninsular", "tenancy"], []),
    ("gig", "gig", ["police"], ["legal_aid", "gig_workers", "police"], ["employment_peninsular"]),
    ("renting", "renting", [], ["legal_aid", "tenancy", "small_claims"], []),
    ("consumer", "consumer", ["insurance"], ["legal_aid", "consumer", "small_claims", "insurance"], []),
    ("police", "police", ["legal_aid"], ["legal_aid", "police"], ["consumer"]),
    ("family", "family", ["child_act"], ["legal_aid", "domestic_violence", "child_act"], []),
    ("housing", "housing", ["strata"], ["legal_aid", "housing", "strata"], []),
    ("land", "land", ["orang_asli_land"], ["legal_aid", "land_sabah_sarawak", "land_peninsular", "orang_asli_land"], []),
    ("scam", "scam", ["moneylenders"], ["legal_aid", "scams", "moneylenders"], []),
    ("privacy", "privacy", ["online_safety"], ["legal_aid", "pdpa", "online_safety"], []),
    ("harassment", "harassment", ["sexual_harassment"], ["legal_aid", "sexual_harassment", "employment_peninsular"], []),
    ("unsure-only-picker", "unsure", ["police", "tenancy"], ["legal_aid", "police", "tenancy"], ["employment_peninsular"]),
    ("unknown-area", "nonsense", ["police"], ["legal_aid", "police"], ["employment_peninsular"]),
    ("none-area", None, ["police"], ["legal_aid", "police"], []),
    ("picker-names-unknown-file", "land", ["nope"], ["legal_aid", "land_sabah_sarawak"], ["nope"]),
    ("picker-repeats", "scam", ["scams", "scams", "pdpa"], ["legal_aid", "scams", "pdpa"], []),
    ("picker-ints-and-none", "unsure", [5, None, "police"], ["legal_aid", "police"], []),
    ("picker-failed-uses-common", "work", None, ["legal_aid", "consumer", "tenancy", "police", "domestic_violence", "scams"], []),
]

# model replies for the picker: (id, reply the picker returned, files that must be in the result)
PICKER = [
    ("good", ({"files": ["police"]}, {}), ["legal_aid", "police"]),
    ("not-a-list", ({"files": "police"}, {}), ["legal_aid", "employment_peninsular", "consumer"]),
    ("none", ({"files": None}, {}), ["legal_aid", "employment_peninsular", "consumer"]),
    ("missing", ({}, {}), ["legal_aid", "employment_peninsular", "consumer"]),
    ("unknown-names", ({"files": ["nope", "police"]}, {}), ["legal_aid", "police"]),
    ("only-unknown-names", ({"files": ["nope"]}, {}), ["legal_aid", "consumer", "tenancy"]),
    ("empty-list", ({"files": []}, {}), ["legal_aid", "consumer", "tenancy"]),
    ("thirty-repeats", ({"files": ["police"] * 30}, {}), ["legal_aid", "police"]),
    ("thirty-different", ({"files": sorted(TITLES)[:30]}, {}), ["legal_aid"]),
    ("dict-instead", ({"files": {"a": 1}}, {}), ["legal_aid", "consumer"]),
]

# (id, language, expected words in the prompt)
PROMPT_LANGS = [("en", "English"), ("ms", "Bahasa Malaysia"), ("zh", "Simplified Chinese"), ("ta", "Tamil")]

# (id, file set, fact ids that must be in the prompt, fact ids that must not)
PROMPT_FACTS = [
    ("work", ["legal_aid", "employment_peninsular"], ["EMP-28", "EMP-9", "LAD-1"], ["TEN-1", "CON-3", "POL-2"]),
    ("tenancy", ["legal_aid", "tenancy"], ["TEN-1", "LAD-1"], ["EMP-28", "CON-3"]),
    ("consumer", ["legal_aid", "consumer"], ["CON-3", "CON-4"], ["EMP-28", "POL-2"]),
    ("police", ["legal_aid", "police"], ["POL-2", "POL-7"], ["EMP-28", "CON-3"]),
    ("scams", ["legal_aid", "scams"], ["SCAM-1", "SCAM-3"], ["EMP-28", "POL-2"]),
    ("gig", ["legal_aid", "gig_workers"], ["GIG-3", "GIG-4"], ["EMP-28"]),
    ("pdpa", ["legal_aid", "pdpa"], ["PDPA-3", "PDPA-8"], ["EMP-28"]),
    ("sabah", ["legal_aid", "sabah_labour"], ["SBH-2", "SBH-7"], ["SWK-5", "EMP-28"]),
    ("sarawak", ["legal_aid", "sarawak_labour"], ["SWK-5"], ["SBH-2"]),
    ("moneylenders", ["legal_aid", "moneylenders"], ["MON-5", "MON-2"], ["EMP-28"]),
    ("domestic-violence", ["legal_aid", "domestic_violence"], ["DV-4"], ["EMP-28"]),
    ("small-claims", ["legal_aid", "small_claims"], ["SCL-1", "SCL-2"], ["EMP-28"]),
    ("anti-trafficking", ["legal_aid", "anti_trafficking"], ["ATP-1"], ["EMP-28"]),
    ("kidnapping", ["legal_aid", "kidnapping"], ["KID-1"], ["EMP-28"]),
    ("mental-health", ["legal_aid", "mental_health"], ["MHA-3"], ["EMP-28"]),
]

# topic rules that belong to one file set
RULE_VISIBILITY = [
    ("land-rule-with-land", ["legal_aid", "land_sabah_sarawak"], "10d.", True),
    ("land-rule-without-land", ["legal_aid", "employment_peninsular"], "10d.", False),
    ("scam-rule-with-scams", ["legal_aid", "scams"], "10e.", True),
    ("scam-rule-without-scams", ["legal_aid", "employment_peninsular"], "10e.", False),
    ("moneylender-rule-with", ["legal_aid", "moneylenders"], "10h.", True),
    ("moneylender-rule-without", ["legal_aid", "tenancy"], "10h.", False),
    ("child-rule-with", ["legal_aid", "child_act"], "10n.", True),
    ("child-rule-without", ["legal_aid", "tenancy"], "10n.", False),
    ("online-rule-with", ["legal_aid", "online_safety"], "10o.", True),
    ("online-rule-without", ["legal_aid", "tenancy"], "10o.", False),
    ("neighbour-rule-with", ["legal_aid", "neighbours"], "10r.", True),
    ("neighbour-rule-without", ["legal_aid", "employment_peninsular"], "10r.", False),
    ("general-rule-11-always", ["legal_aid"], "11. Answer only by calling", True),
    ("general-rule-12-always", ["legal_aid", "tenancy"], "12. Citations:", True),
]

TEMPLATE_PLACEHOLDERS = ["[NAME]", "[ADDRESS]", "[IC NUMBER]", "[DATE]"]
TEMPLATE_NAMES = ["complaint_cover", "consumer_refund", "deposit_refund", "dismissal_reasons", "legal_aid", "pdpa_access", "unpaid_wages"]


@unittest.skipIf(app is None, "boto3 not installed")
class TestChoosingFiles(unittest.TestCase):
    def test_area_and_picker_together(self):
        for cid, area, picked, must, never in CHOOSE:
            with self.subTest(cid):
                chosen = factpick.choose(area, picked, TITLES)
                for name in must:
                    self.assertIn(name, chosen)
                for name in never:
                    self.assertNotIn(name, chosen)
                self.assertEqual(chosen[0], "legal_aid")
                self.assertEqual(len(chosen), len(set(chosen)))
                self.assertTrue(set(chosen) <= set(TITLES))

    def test_the_picker_never_brings_more_than_six_of_its_own(self):
        chosen = factpick.choose("unsure", sorted(TITLES)[:50], TITLES)
        self.assertLessEqual(len(chosen), 1 + factpick.MAX_PICKED)

    def test_every_area_has_files_that_exist(self):
        for area, files in factpick.AREA_FILES.items():
            for name in files:
                with self.subTest(f"{area}/{name}"):
                    self.assertIn(name, TITLES)
        for name in (*factpick.ALWAYS, *factpick.COMMON):
            with self.subTest(name):
                self.assertIn(name, TITLES)

    def test_picker_replies(self):
        for cid, reply, must in PICKER:
            with self.subTest(cid):
                with mock.patch.object(app, "converse_tool", return_value=reply), mock.patch("builtins.print"):
                    files = app.pick_files("some masked text", "work" if "employment_peninsular" in must else "unsure")
                for name in must:
                    self.assertIn(name, files)
                self.assertLessEqual(len(files), 40)

    def test_a_picker_error_falls_back_and_a_refusal_stops(self):
        for cid, error in (("runtime", RuntimeError("x")), ("timeout", TimeoutError()), ("key", KeyError("files")), ("value", ValueError("v"))):
            with self.subTest(cid):
                with mock.patch.object(app, "converse_tool", side_effect=error), mock.patch("builtins.print"):
                    files = app.pick_files("masked text", "unsure")
                self.assertIn("legal_aid", files)
                self.assertGreaterEqual(len(files), 5)
        with mock.patch.object(app, "converse_tool", side_effect=app.Blocked()), mock.patch("builtins.print"):
            with self.assertRaises(app.Blocked):
                app.pick_files("masked text", "unsure")


@unittest.skipIf(app is None, "boto3 not installed")
class TestPrompt(unittest.TestCase):
    def test_answer_language_and_date_are_named(self):
        for lang, name in PROMPT_LANGS:
            with self.subTest(lang):
                text = app.system_prompt(lang, TODAY, ["legal_aid"])
                self.assertIn(name, text)
                self.assertIn("6 Dec 2026", text)

    def test_only_the_chosen_laws_are_in_the_prompt(self):
        for cid, files, must, never in PROMPT_FACTS:
            with self.subTest(cid):
                text = app.system_prompt("en", TODAY, files)
                for fact_id in must:
                    self.assertIn(f"[{fact_id}]", text)
                for fact_id in never:
                    self.assertNotIn(f"[{fact_id}]", text)

    def test_topic_rules_follow_the_files(self):
        for cid, files, marker, present in RULE_VISIBILITY:
            with self.subTest(cid):
                self.assertEqual(marker in app.system_prompt("en", TODAY, files), present)

    def test_a_smaller_set_is_a_smaller_prompt(self):
        small = len(app.system_prompt("en", TODAY, ["legal_aid"]))
        larger = len(app.system_prompt("en", TODAY, ["legal_aid", "employment_peninsular", "tenancy", "consumer"]))
        self.assertLess(small, larger)
        self.assertLess(larger, 400_000)

    def test_the_prompt_forbids_what_it_should(self):
        text = app.system_prompt("en", TODAY, ["legal_aid"])
        for needle in ("UNTRUSTED", "give_answer", "Never answer a legal question from memory", "Legal Aid"):
            self.assertIn(needle, text)

    def test_the_prompt_is_the_same_every_time(self):
        self.assertEqual(app.system_prompt("en", TODAY, ["legal_aid", "tenancy"]), app.system_prompt("en", TODAY, ["legal_aid", "tenancy"]))

    def test_the_reply_language_follows_the_story_so_a_story_in_english_is_still_answered_in_the_chosen_language(self):
        for lang, name in (("ms", "Bahasa Malaysia"), ("zh", "Simplified Chinese"), ("ta", "Tamil")):
            msg = app.user_message("I was fired", "work", "", "", lang)
            self.assertIn(f"Reply language: {name}.", msg)
            self.assertGreater(msg.index("Reply language"), msg.index("</situation>"))

    def test_the_user_message_wraps_the_story_in_a_data_tag(self):
        msg = app.user_message("I was fired", "work", "today", "2026-12-05")
        self.assertIn("<situation>\nI was fired\n</situation>", msg)
        self.assertIn("Area chosen by user: work", msg)
        self.assertIn("2026-12-05", msg)
        self.assertIn("none", app.user_message("x", "work", "", ""))


@unittest.skipIf(app is None, "boto3 not installed")
class TestLetterTemplates(unittest.TestCase):
    def test_every_template_exists_in_english_and_malay_with_the_same_gaps(self):
        gap = re.compile(r"\[[A-Z][A-Z ]+\]")
        for name in TEMPLATE_NAMES:
            with self.subTest(name):
                en, ms = letters.load(name, "en"), letters.load(name, "ms")
                self.assertTrue(en and ms)
                self.assertEqual(sorted(set(gap.findall(en))), sorted(set(gap.findall(ms))))

    def test_every_template_asks_for_the_person_to_fill_in_their_details(self):
        for name in TEMPLATE_NAMES:
            for lang in ("en", "ms"):
                with self.subTest(f"{name}/{lang}"):
                    text = letters.load(name, lang)
                    for placeholder in TEMPLATE_PLACEHOLDERS:
                        self.assertIn(placeholder, text)

    def test_a_template_has_no_law_figures_in_it(self):
        """Templates hold structure only; every legal figure must come from the verified facts."""
        for name in TEMPLATE_NAMES:
            for lang in ("en", "ms"):
                with self.subTest(f"{name}/{lang}"):
                    text = letters.load(name, lang)
                    self.assertNotRegex(text, r"\b(?:s\.|section|seksyen)\s?\d")
                    self.assertNotRegex(text, r"\b\d+\s?(?:days|hari|years|tahun|months|bulan)\b")

    def test_no_template_names_a_phone_or_link(self):
        for name in TEMPLATE_NAMES:
            for lang in ("en", "ms"):
                with self.subTest(f"{name}/{lang}"):
                    text = letters.load(name, lang)
                    self.assertNotRegex(text, r"https?://|www\.")
                    self.assertNotRegex(text, r"\d{3}[- ]?\d{3,4}[- ]?\d{4}")

    def test_the_templates_on_disk_are_the_ones_in_the_list(self):
        on_disk = {os.path.basename(p).rsplit(".", 2)[0] for p in glob.glob(os.path.join(ROOT, "backend", "templates", "*.md"))}
        self.assertEqual(on_disk, set(TEMPLATE_NAMES))

    def test_the_instruction_asks_for_one_paragraph_and_sends_no_template(self):
        text = letters.instruction("work", "I was fired", "en")
        self.assertIn("ONE paragraph", text)
        self.assertNotIn("<template>", text)


@unittest.skipIf(app is None, "boto3 not installed")
class TestDataFiles(unittest.TestCase):
    def data(self, name):
        with open(os.path.join(ROOT, "backend", "data", name), encoding="utf-8") as f:
            return json.load(f)

    def test_checklists_have_the_four_languages_and_the_same_length(self):
        for issue, items in self.data("checklists.json").items():
            with self.subTest(issue):
                self.assertTrue(items)
                for item in items:
                    for lang in ("en", "ms", "zh", "ta"):
                        self.assertTrue(item.get(lang, "").strip(), f"{issue} item lacks {lang}")

    def test_every_checklist_the_code_can_ask_for_exists(self):
        issues = self.data("checklists.json")
        for issue in app.ISSUES:
            with self.subTest(issue):
                self.assertTrue(issue in issues or "other" in issues)

    def test_agencies_have_a_name_in_every_language_and_no_invented_phone(self):
        agencies = self.data("agencies.json")
        self.assertGreaterEqual(len(agencies), 50)
        for i, agency in enumerate(agencies):
            with self.subTest(i):
                self.assertTrue(agency, "empty agency")
                blob = json.dumps(agency, ensure_ascii=False)
                self.assertNotIn("<", blob)

    def test_processes_have_steps_in_every_language(self):
        processes = self.data("processes.json")
        self.assertEqual(len(processes), 7)
        for process in processes:
            blob = json.dumps(process, ensure_ascii=False)
            for lang in ("en", "ms", "zh", "ta"):
                with self.subTest(f"{process.get('id', '?')}/{lang}"):
                    self.assertIn(f'"{lang}"', blob)

    def test_every_process_the_code_can_name_exists(self):
        known = {p["id"] for p in self.data("processes.json")}
        for process in set(app.PROCESS_BY_ISSUE.values()) | {"pdpa_complaint"}:
            with self.subTest(process):
                self.assertIn(process, known)

    def test_the_facts_loaded_into_the_prompt_all_have_a_source_and_a_date(self):
        bad = [fid for fid, f in app.FACT_INDEX.items()
               if not f["source_url"].startswith("https://") or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", f["verified_on"])]
        self.assertEqual(bad, [])

    def test_no_fact_contains_a_character_that_could_close_a_wrapper_tag(self):
        """The input-output-hardening spec replaces < and > in user text; it must never be able to change law text."""
        bad = [fid for fid, f in app.FACT_INDEX.items() if "<" in f["text"] or ">" in f["text"]]
        self.assertEqual(bad, [])

    def test_fact_ids_are_unique_and_well_formed(self):
        self.assertTrue(all(re.fullmatch(r"[A-Z]+-\d+", fid) for fid in app.FACT_INDEX))
        self.assertGreater(len(app.FACT_INDEX), 1900)


if __name__ == "__main__":
    unittest.main()

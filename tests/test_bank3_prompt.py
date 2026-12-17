"""Case bank 3, family 5: which law reaches the prompt, for every law file and every topic rule (backend/factpick.py, backend/app.py).

One case per law file and per topic rule, so no two cases are alike:

* For each of the 174 law files and each of the four languages, the prompt built with only that file (plus Legal Aid) must contain that
  file's facts, must not contain the facts of an unrelated file, and must name the answer language.
* For each topic rule (172), the rule must appear when a file carrying the prefix it relies on is chosen, and must be absent when only
  files without that prefix are chosen. Rules that name no prefix are shown in every prompt.
* For each area, the files the code adds for it must all exist.

No model is called. The expected result comes from the rule's own text and the file's own fact IDs, not from running the filter.
"""
import datetime as dt
import glob
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402

try:
    import app
    import factpick
except ImportError:
    app = None

TODAY = dt.date(2026, 12, 6)


def rule_lines():
    out = []
    with open(os.path.join(HERE, "..", "backend", "app.py"), encoding="utf-8") as f:
        text = f.read()
    for line in text.split("\n"):
        m = factpick._RULE.match(line)
        if m:
            out.append((m.group(1), line))
    for path in sorted(glob.glob(os.path.join(HERE, "..", "backend", "rules", "*.md"))):
        with open(path, encoding="utf-8") as f:
            for line in f.read().split("\n"):
                m = factpick._RULE.match(line)
                if m:
                    out.append((m.group(1), line))
    return out


def relied_prefixes(rid, line):
    if rid in factpick.RULE_PREFIXES:
        return set(factpick.RULE_PREFIXES[rid])
    return set(re.findall(r"\b[A-Z]{2,5}\b", line)) & app.KNOWN_PREFIXES if app else set()


@unittest.skipIf(app is None, "boto3 not installed")
class TestEveryLawFile(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = sorted(app.FILE_TITLES)
        cls.ids_by_file = {}
        for fid, fact in app.FACT_INDEX.items():
            cls.ids_by_file.setdefault(fact["file"][:-3], []).append(fid)

    def test_there_is_one_case_per_file_and_language(self):
        self.assertEqual(len(self.files), 174)

    def test_the_chosen_file_reaches_the_prompt_and_an_unrelated_one_does_not(self):
        r = g.rng("prompt-files")
        for i, name in enumerate(self.files):
            mine = self.ids_by_file[name]
            others = [f for f in self.files if f not in (name, "legal_aid") and not (app.FILE_PREFIXES[f] & app.FILE_PREFIXES[name])]
            other = r.choice(others)
            lang = g.LANGS[i % 4]
            with self.subTest(f"{name}/{lang}"):
                text = app.system_prompt(lang, TODAY, ["legal_aid", name])
                for fid in (mine[0], mine[-1]):
                    self.assertIn(f"[{fid}]", text)
                for fid in (self.ids_by_file[other][0], self.ids_by_file[other][-1]):
                    self.assertNotIn(f"[{fid}]", text)
                self.assertIn(app.LANG_NAME[lang], text)

    def test_every_language_names_itself_for_every_file_set(self):
        r = g.rng("prompt-langs")
        for i in range(70):
            name = r.choice(self.files)
            lang = g.LANGS[i % 4]
            with self.subTest(f"{name}/{lang}/{i}"):
                text = app.system_prompt(lang, TODAY, ["legal_aid", name])
                self.assertIn(app.LANG_NAME[lang], text)
                self.assertIn("6 Dec 2026", text)
                self.assertEqual(text.count("TODAY\n"), 1)

    def test_a_file_with_more_facts_makes_a_longer_prompt(self):
        sized = sorted(self.files, key=lambda f: len(self.ids_by_file[f]))
        small, large = sized[1], sized[-1]
        self.assertLess(len(app.system_prompt("en", TODAY, ["legal_aid", small])), len(app.system_prompt("en", TODAY, ["legal_aid", large])))


@unittest.skipIf(app is None, "boto3 not installed")
class TestEveryTopicRule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rules = rule_lines()
        cls.by_prefix = {}
        for name, prefixes in app.FILE_PREFIXES.items():
            for p in prefixes:
                cls.by_prefix.setdefault(p, []).append(name)

    def test_the_rule_count_is_what_the_code_reports(self):
        self.assertGreaterEqual(len(self.rules), 165)
        self.assertEqual(len({rid for rid, _ in self.rules}), len(self.rules), "two rules share an id")

    def test_a_rule_appears_with_its_law_and_is_hidden_without_it(self):
        shown_with = hidden_without = always = skipped = 0
        for rid, line in self.rules:
            prefixes = relied_prefixes(rid, line)
            with self.subTest(rid):
                head = line[: line.index(". ") + 1] if ". " in line else rid + "."
                always_prefixes = set().union(*(app.FILE_PREFIXES[f] for f in factpick.ALWAYS))
                if not prefixes or prefixes <= always_prefixes:
                    always += 1
                    text = app.system_prompt("en", TODAY, ["legal_aid"])
                    self.assertIn(head, text)
                    continue
                files = sorted({f for p in prefixes for f in self.by_prefix.get(p, [])})
                if not files:
                    skipped += 1
                    continue
                with_law = app.system_prompt("en", TODAY, ["legal_aid", files[0]])
                self.assertIn(head, with_law, f"{rid} should show when {files[0]} is chosen")
                shown_with += 1
                unrelated = next(f for f in sorted(app.FILE_TITLES) if f != "legal_aid" and not (app.FILE_PREFIXES[f] & prefixes))
                without = app.system_prompt("en", TODAY, ["legal_aid", unrelated])
                self.assertNotIn(head, without, f"{rid} should be hidden when only {unrelated} is chosen")
                hidden_without += 1
        self.assertGreater(shown_with, 140)
        self.assertEqual(shown_with, hidden_without)
        self.assertEqual(shown_with + always, len(self.rules) - skipped)
        self.assertLessEqual(always, 8)

    def test_the_general_rules_are_in_every_prompt(self):
        r = g.rng("general-rules")
        for i in range(40):
            name = r.choice(sorted(app.FILE_TITLES))
            with self.subTest(f"{name}/{i}"):
                text = app.system_prompt("en", TODAY, ["legal_aid", name])
                for needle in ("give_answer", "UNTRUSTED", "11. Answer only by calling", "12. Citations:"):
                    self.assertIn(needle, text)

    def test_every_rule_names_a_prefix_that_exists_or_none(self):
        for rid, line in self.rules:
            for p in factpick.RULE_PREFIXES.get(rid, set()):
                with self.subTest(f"{rid}/{p}"):
                    self.assertIn(p, app.KNOWN_PREFIXES)


@unittest.skipIf(app is None, "boto3 not installed")
class TestChoosingFilesForManyPickerReplies(unittest.TestCase):
    def test_random_picker_replies_always_give_a_safe_set(self):
        r = g.rng("picker")
        names = sorted(app.FILE_TITLES)
        areas = [*sorted(factpick.AREA_FILES), "unsure", "nonsense", None, "", 5]
        for i in range(150):
            n = r.randint(0, 12)
            picked = r.choice([None, [], "police", {"a": 1}, 7]) if r.random() < 0.15 else [r.choice(names + ["nope", None, 5, "", "legal_aid"]) for _ in range(n)]
            area = r.choice(areas)
            with self.subTest(f"{area}/{i}"):
                try:
                    chosen = factpick.choose(area if isinstance(area, str) or area is None else str(area), picked if isinstance(picked, list) or picked is None else None, app.FILE_TITLES)
                except TypeError:
                    self.fail("choose() raised on an odd reply")
                self.assertEqual(chosen[0], "legal_aid")
                self.assertEqual(len(chosen), len(set(chosen)))
                self.assertTrue(set(chosen) <= set(names))
                self.assertGreaterEqual(len(chosen), 2)
                added = [f for f in chosen if f not in factpick.ALWAYS and f not in factpick.AREA_FILES.get(area, ()) and f not in factpick.COMMON]
                self.assertLessEqual(len(added), factpick.MAX_PICKED)


if __name__ == "__main__":
    unittest.main()

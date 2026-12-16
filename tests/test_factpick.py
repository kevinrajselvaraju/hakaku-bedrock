"""Only the matching law files and rules go into a prompt."""
import contextlib
import datetime
import io
import os
import re
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

import factpick  # noqa: E402

try:
    import app
except ImportError:
    app = None

TODAY = datetime.date(2026, 12, 6)


@unittest.skipIf(app is None, "boto3 not installed")
class TestPick(unittest.TestCase):
    def test_named_files_exist(self):
        named = set(factpick.ALWAYS) | set(factpick.COMMON) | {f for v in factpick.AREA_FILES.values() for f in v}
        self.assertEqual(named - set(app.FILE_TITLES), set())
        self.assertEqual(set(factpick.AREA_FILES), app.AREAS - {"unsure"})

    def test_every_file_has_a_title_and_prefix(self):
        self.assertEqual(set(app.FILE_TITLES), set(app.FILE_PREFIXES))

    def test_every_topic_rule_is_tied_to_a_file_or_is_general(self):
        general = {"10", "10b", "10c"}
        for line in app.system_prompt("en", TODAY).split("\n"):
            found = re.match(r"(10[a-z]*)\. ", line)
            if found and found.group(1) not in general:
                needed = factpick.RULE_PREFIXES.get(found.group(1)) or (
                    set(re.findall(r"\b[A-Z]{2,5}\b", line)) & app.KNOWN_PREFIXES)
                self.assertTrue(needed, found.group(1) + " would be sent with every question")

    def test_prompt_holds_only_the_chosen_files(self):
        p = app.system_prompt("en", TODAY, factpick.choose("renting", ["small_claims"], app.FILE_TITLES))
        for wanted in ("[TEN-1]", "[SCL-1]", "[LAD-1]", "10l. ", "10m. ", "10c. ", "11. Answer only", "12. Citations"):
            self.assertIn(wanted, p)
        for absent in ("[ARM-1]", "[EMP-1]", "10bm. ", "10e. "):
            self.assertNotIn(absent, p)

    def test_prompt_is_much_smaller(self):
        full = len(app.system_prompt("en", TODAY))
        for area in app.AREAS:
            for picked in (["contracts"], None):
                size = len(app.system_prompt("en", TODAY, factpick.choose(area, picked, app.FILE_TITLES)))
                self.assertLess(size, full / 3, area)

    def test_model_picks_are_added_and_unknown_names_dropped(self):
        with mock.patch.object(app, "converse_tool", return_value=({"files": ["arms", "nonsense", 3]}, {})):
            self.assertEqual(app.pick_files("x", "police"), ["legal_aid", "police", "arms"])

    def test_a_failed_pick_falls_back_to_common_files_without_logging_text(self):
        out = io.StringIO()
        with mock.patch.object(app, "converse_tool", side_effect=RuntimeError("SECRET")), contextlib.redirect_stdout(out):
            files = app.pick_files("SECRET", "unsure")
        self.assertTrue(set(factpick.COMMON) <= set(files))
        self.assertNotIn("SECRET", out.getvalue())


if __name__ == "__main__":
    unittest.main()


class TestPromptCache(unittest.TestCase):
    def test_cache_point_only_when_switched_on(self):
        import os
        try:
            import app
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")
        os.environ.pop("PROMPT_CACHE", None)
        self.assertEqual(app.system_blocks("x"), [{"text": "x"}])
        os.environ["PROMPT_CACHE"] = "1"
        try:
            self.assertEqual(app.system_blocks("x")[1], {"cachePoint": {"type": "default"}})
        finally:
            del os.environ["PROMPT_CACHE"]

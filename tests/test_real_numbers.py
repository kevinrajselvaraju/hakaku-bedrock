"""trust.json comes only from a real run; impact.html and the result screen point at the evidence."""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, os.path.join(ROOT, "evals"))
sys.path.insert(0, os.path.join(ROOT, "backend"))
import run  # noqa: E402


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class TestTrustJson(unittest.TestCase):
    def one_run(self, status, argv):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "evals"))
            os.makedirs(os.path.join(tmp, "frontend"))
            with mock.patch.object(run, "ROOT", tmp), \
                    mock.patch.object(run, "call_api", return_value=(status, {"error": "x"}, "")), \
                    mock.patch.object(run, "load_cases", return_value=run.load_cases()[:1]), \
                    mock.patch("builtins.print"):
                code = run.main(argv)
            path = os.path.join(tmp, "frontend", "trust.json")
            return code, (json.load(open(path, encoding="utf-8")) if os.path.exists(path) else None)

    def test_api_run_writes_trust_json_with_its_source(self):
        code, data = self.one_run(400, ["--api", "https://example.test/prod"])
        self.assertEqual(code, 0)
        self.assertEqual(data["source"], "deployed API")
        self.assertEqual(data["cases"], 1)

    def test_unreachable_model_writes_nothing(self):
        code, data = self.one_run(500, ["--api", "https://example.test/prod"])
        self.assertEqual(code, 2)
        self.assertIsNone(data)

    def test_no_invented_numbers_are_committed(self):
        if os.path.exists(os.path.join(ROOT, "frontend", "trust.json")):
            self.skipTest("trust.json present: it must come from a real run (see docs/EVALS.md)")
        self.assertIn("run.py --api", read("docs", "EVALS.md"))


class TestPages(unittest.TestCase):
    def test_deploy_scripts_run_the_stats_function_and_keep_stats_json(self):
        for name in ("deploy.ps1", "deploy.sh"):
            text = read(name)
            self.assertIn("StatsFunction", text, name)
            self.assertIn("lambda invoke", text, name)
            self.assertIn('--exclude "stats.json"', text, name)
            self.assertIn("HAKAKU_STARTED", text, name)

    def test_impact_page_says_when_counting_started(self):
        page = read("frontend", "impact.html")
        self.assertIn("HAKAKU_STARTED", page)
        self.assertIn("Counting started on {date}", page)
        self.assertIn("Pengiraan bermula pada {date}", page)
        self.assertIn('src="config.js"', page)

    def test_result_screen_links_trust_and_impact_in_four_languages(self):
        page = read("frontend", "index.html")
        self.assertIn('href="trust.html" data-i="chk"', page)
        self.assertIn('href="impact.html" data-i="imp"', page)
        for lang in ("en", "ms", "zh", "ta"):
            line = next(x for x in page.splitlines() if x.startswith(" %s:{" % lang))
            self.assertIn("chk:'", line, lang)
            self.assertIn("imp:'", line, lang)
        # The three strings must not be mixed up (the note about processing is not a link label).
        en = next(x for x in page.splitlines() if x.startswith(" en:{"))
        self.assertIn("chk:'How we check our answers'", en)
        self.assertIn("imp:'Impact figures'", en)
        self.assertIn("b3n:'The AI step may be processed outside Malaysia.'", en)
        self.assertIn("How we check our answers", page)


if __name__ == "__main__":
    unittest.main()

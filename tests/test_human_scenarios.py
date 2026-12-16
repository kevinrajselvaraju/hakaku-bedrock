"""evals/human_run.py: the scenario file is usable and the offline run is free, repeatable and harmless."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))
RUNNER = os.path.join(ROOT, "evals", "human_run.py")
HUMAN = os.path.join(ROOT, "evals", "human")
AREAS = {"work", "gig", "renting", "consumer", "police", "family", "housing", "land", "scam", "privacy", "harassment"}
# The run happens in its own process, with every network connection refused.
NO_NETWORK = ("import runpy, socket, sys\n"
              "def refuse(*a, **k): raise SystemExit('the offline run tried to open a connection')\n"
              "socket.socket.connect = socket.create_connection = refuse\n"
              "sys.argv = sys.argv[1:]\n"
              "runpy.run_path(sys.argv[0], run_name='__main__')\n")

try:
    import boto3  # noqa: F401
except ImportError:
    boto3 = None


def scenarios():
    with open(os.path.join(HUMAN, "scenarios.yaml"), encoding="utf-8") as f:
        return [json.loads(line.strip()[2:]) for line in f if line.strip().startswith("- {")]


def read(*parts):
    with open(os.path.join(ROOT, *parts), "rb") as f:
        return f.read()


class TestScenarioFile(unittest.TestCase):
    def test_enough_of_every_language_and_area(self):
        rows = scenarios()
        self.assertGreaterEqual(len(rows), 45)
        self.assertTrue(all(n >= 6 for n in Counter(r["language"] for r in rows).values()))
        self.assertEqual({r["language"] for r in rows}, {"en", "ms", "zh", "ta"})
        self.assertEqual(AREAS - {r["area"] for r in rows}, set())

    def test_fixtures_are_marked_as_samples(self):
        import intake

        names = [r["file"] for r in scenarios() if "file" in r]
        self.assertTrue(names)
        for name in names:
            with open(os.path.join(HUMAN, name), "rb") as f:
                self.assertTrue(intake.docx_text(f.read()).startswith("SAMPLE - NOT A REAL DOCUMENT"), name)


@unittest.skipUnless(boto3, "boto3 is not installed")
class TestRunner(unittest.TestCase):
    def run_offline(self, out):
        return subprocess.run([sys.executable, "-c", NO_NETWORK, RUNNER, "--offline", "--out", out],
                              capture_output=True, encoding="utf-8", timeout=600, env={**os.environ, "PYTHONUTF8": "1"})

    def test_file_validates(self):
        done = subprocess.run([sys.executable, RUNNER, "--validate"], capture_output=True, encoding="utf-8", timeout=120)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_offline_run_finishes_is_repeatable_and_writes_no_published_numbers(self):
        before = read("frontend", "trust.json"), read("evals", "report.md")
        reports = []
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            for out in (first, second):
                done = self.run_offline(out)
                self.assertEqual(done.returncode, 0, done.stdout[-2000:] + done.stderr[-2000:])
                with open(os.path.join(out, "report-offline.md"), encoding="utf-8") as f:
                    reports.append(f.read())
        self.assertEqual(reports[0], reports[1])
        for row in scenarios():  # every scenario ran; a FAIL is a finding, not a test failure
            self.assertIn(row["id"], done.stdout)
        self.assertEqual(before, (read("frontend", "trust.json"), read("evals", "report.md")))


if __name__ == "__main__":
    unittest.main()

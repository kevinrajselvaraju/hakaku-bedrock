"""Runs the unit tests and draws docs/tests-map.svg: one box per test class, one square per test.

Green = passed, red = failed, grey = skipped (usually because boto3 is not installed).
Regenerate with:  python scripts/tests_map.py
"""
import os
import re
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import treemap as T  # noqa: E402

# Test class -> plain-English area shown on the map.
AREAS = {
    "TestDeadlines": "Deadline calculator", "TestNoticePeriod": "Deadline calculator", "TestNewDeadlineTypes": "Deadline calculator",
    "TestAreaDeadlineCards": "Deadline calculator", "TestWageDeadlineAndFeedback": "Deadline calculator",
    "TestFactsLoader": "Verified facts loader", "TestFactsBox": "Verified facts loader", "TestFactIndex": "Citations and sources",
    "TestCitations": "Citations and sources", "TestEpfFactsAreCitable": "Citations and sources", "TestPrompt": "Prompt safety rules",
    "TestNewTopics": "Housing, family, consumer", "TestLand": "Land and native rights", "TestScams": "Scams and lending",
    "TestMoneylenders": "Scams and lending", "TestPdpa": "Privacy (PDPA)", "TestGigConciliation": "Gig workers",
    "TestResolvedItems": "Law gaps closed", "TestEmploymentCoreRights": "Employment, EPF, SOCSO", "TestEpfSocso": "Employment, EPF, SOCSO",
}


def run():
    suite = unittest.defaultTestLoader.discover(os.path.join(ROOT, "tests"))
    status = {}

    def walk(s):
        for t in s:
            walk(t) if isinstance(t, unittest.TestSuite) else status.setdefault(t.id(), "pass")
    walk(suite)  # collect every test id first: running the suite empties it
    result = unittest.TestResult()
    # Silence the app's own log lines while the tests run.
    real_stdout, sys.stdout = sys.stdout, open(os.devnull, "w")
    try:
        suite.run(result)
    finally:
        sys.stdout.close()
        sys.stdout = real_stdout
    for t, _ in result.failures + result.errors:
        status[t.id()] = "fail"
    for t, _ in result.skipped:
        status[t.id()] = "skip"
    return status


def build(status):
    areas = {}
    for tid, st in status.items():
        cls = tid.split(".")[-2]
        name = AREAS.get(cls) or re.sub(r"(?<!^)(?=[A-Z])", " ", cls.replace("Test", "", 1)).strip()
        areas.setdefault(name, []).append((st, tid.split(".")[-1].replace("test_", "").replace("_", " ")))
    counts = {k: sum(1 for s in status.values() if s == k) for k in ("pass", "fail", "skip")}
    body, height = T.draw_areas(list(areas.items()), 1000)
    sub = "Each bordered box is one area of the app. Each square is one automated check."
    legend = [(T.COLOURS["pass"], f"Passed: {counts['pass']}"), (T.COLOURS["fail"], f"Failed: {counts['fail']}"),
              (T.COLOURS["skip"], f"Skipped: {counts['skip']}")]
    title = f"{len(status)} automated tests across {len(areas)} areas"
    return T.svg_page(title, sub, legend, body, 1000, height), counts


if __name__ == "__main__":
    svg, counts = build(run())
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "tests-map.svg"), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote docs/tests-map.svg", counts)

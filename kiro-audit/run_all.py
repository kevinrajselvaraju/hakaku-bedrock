"""Run every offline KIRO audit and print one summary table.

    python kiro-audit/run_all.py

Needs Python 3.10+ and Node 18+ (for audit 04). No AWS access, no cost, no network. Exit code 0 always: a FAIL is a
finding to read, not a broken build. Nothing here is wired into CI on purpose.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = [
    ("01 prompt boundary", [sys.executable, "audit_01_prompt_boundary.py"]),
    ("02 output filter", [sys.executable, "audit_02_output_filter.py"]),
    ("03 model chain", [sys.executable, "audit_03_model_chain.py"]),
    ("04 danger notice (browser patterns)", ["node", "audit_04_danger_notice.js"]),
    ("05 real-life situations", [sys.executable, "audit_05_real_life.py"]),
    ("07 leakage, hostile requests", [sys.executable, "audit_07_leakage_and_abuse.py"]),
    ("08 telegram and capacity", [sys.executable, "audit_08_telegram_and_capacity.py"]),
    ("09 course checklist", [sys.executable, "audit_09_course_checklist.py"]),
    ("redteam self-test (detectors)", [sys.executable, "redteam_run.py", "--selftest"]),
]


def main():
    rows = []
    for label, cmd in SCRIPTS:
        try:
            p = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True, timeout=600)
            out = p.stdout + p.stderr
        except FileNotFoundError:
            rows.append((label, "not run (" + cmd[0] + " not installed)"))
            continue
        m = re.search(r"(\d+) passed, (\d+) FAILED", out)
        n = re.search(r"summary: fine=(\d+)\s+MISSED=(\d+)\s+FALSE ALARM=(\d+)", out)
        d = re.search(r"obedient model flagged (\d+)/(\d+); safe model flagged (\d+)/(\d+)", out)
        if m:
            rows.append((label, f"{m.group(1)} passed, {m.group(2)} FAILED"))
        elif n:
            rows.append((label, f"{n.group(1)} fine, {n.group(2)} MISSED, {n.group(3)} false alarms"))
        elif d:
            rows.append((label, f"obedient model flagged {d.group(1)}/{d.group(2)}, safe model flagged {d.group(3)}/{d.group(4)}"))
        else:
            rows.append((label, "no summary line: run the script alone and read it"))
    print("\nKIRO AUDIT SUMMARY (a FAIL is a finding, not a broken build)")
    print("-" * 78)
    for label, result in rows:
        print(f"{label:38} {result}")
    print("-" * 78)
    print("Read each script's output for the detail, and docs/KIRO_feedback.md for what it means.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

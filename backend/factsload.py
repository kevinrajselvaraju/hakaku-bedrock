"""Loads the verified law base for the prompt.

Only the verified parts reach the model. Any section headed "Not yet verified"
is removed, so unverified claims can never be quoted to a user.
"""
import glob
import os
import re

FACTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts")
_UNVERIFIED = re.compile(r"\n## Not yet verified.*?(?=\n## |\Z)", re.S | re.I)
_LESSONS = re.compile(r"\n## Lessons.*?(?=\n## |\Z)", re.S | re.I)


def strip_unverified(text):
    text = _UNVERIFIED.sub("\n", text)
    text = _LESSONS.sub("\n", text)
    return text.strip()


def load_verified(facts_dir=FACTS_DIR):
    parts = []
    for path in sorted(glob.glob(os.path.join(facts_dir, "*.md"))):
        if os.path.basename(path).lower() == "readme.md":
            continue
        with open(path, encoding="utf-8") as f:
            parts.append(strip_unverified(f.read()))
    return "\n\n".join(parts)

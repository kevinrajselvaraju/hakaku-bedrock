"""Loads the verified law base for the prompt.

Only the verified parts reach the model. Any section headed "Not yet verified"
is removed, so unverified claims can never be quoted to a user.
"""
import datetime as dt
import glob
import os
import re

FACTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "facts")
_UNVERIFIED = re.compile(r"\n## Not yet verified.*?(?=\n## |\Z)", re.S | re.I)
_LESSONS = re.compile(r"\n## Lessons.*?(?=\n## |\Z)", re.S | re.I)


_COMMENT = re.compile(r"[ \t]*<!--.*?-->\n?", re.S)
_SRC = re.compile(r"<!--\s*src:\s*(.+?)\s*\|\s*(\S+)\s*-->")
_FACT = re.compile(r"- \[([A-Z]+-\d+)\] (.*)")
_SECTION = re.compile(r"\bss?\.\s?\d+[A-Z]*(?:\(\w+\))*")
_VERIFIED_ON = re.compile(r"Verified[^.\n]*?\b(\d{1,2} [A-Z][a-z]{2} \d{4})")


def strip_unverified(text):
    text = _UNVERIFIED.sub("\n", text)
    text = _LESSONS.sub("\n", text)
    return text.strip()


def load_verified(facts_dir=FACTS_DIR, files=None):
    """The text that goes into the prompt: verified sections, without source comments.

    files limits it to those file names without ".md"; None means every file.
    """
    return "\n\n".join(_COMMENT.sub("", t).strip() for name, t in _verified_files(facts_dir)
                       if files is None or name[:-3] in files)


def load_titles(facts_dir=FACTS_DIR):
    """{file name without ".md": its heading}."""
    return {name[:-3]: text.split("\n", 1)[0].lstrip("# ").replace(" - verified entries only", "")
            .replace(" (verified entries only)", "") for name, text in _verified_files(facts_dir)}


def _verified_files(facts_dir):
    for path in sorted(glob.glob(os.path.join(facts_dir, "*.md"))):
        if os.path.basename(path).lower() == "readme.md":
            continue
        with open(path, encoding="utf-8") as f:
            yield os.path.basename(path), strip_unverified(f.read())


def load_index(facts_dir=FACTS_DIR):
    """{fact_id: {text, source_url, verified_on, act, section, file}} for verified facts only."""
    index = {}
    for name, text in _verified_files(facts_dir):
        found = _VERIFIED_ON.search(text)
        verified_on = dt.datetime.strptime(found.group(1), "%d %b %Y").date().isoformat() if found else ""
        src, current = None, None
        for line in text.splitlines():
            marker, fact = _SRC.search(line), _FACT.match(line)
            if marker:
                src, current = marker.groups(), None
            elif fact:
                fact_id, body = fact.groups()
                if fact_id in index:
                    raise ValueError(f"duplicate fact id {fact_id}")
                section = _SECTION.search(body)
                current = index[fact_id] = {
                    "text": body, "act": src[0] if src else "", "source_url": src[1] if src else "",
                    "section": section.group(0) if section else "", "verified_on": verified_on, "file": name,
                }
            elif current and line.startswith("  "):
                current["text"] += " " + line.strip().lstrip("- ")
            else:
                current = None
    return index

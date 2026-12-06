"""The WhatsApp summary: a check that it is in the reply language, and a plain-code rebuild when it is not.

The model sometimes writes the summary in Malay for an English reply (or the reverse). Code checks the
words and, if they are wrong, builds the summary again from parts that are already in the right language.
"""
import re

MALAY = frozenset(
    "yang dan anda untuk dengan tidak dalam dari atau ini itu akan mesti pada jika telah majikan gaji "
    "boleh sila hubungi bawa simpan semua hari bayar dibayar tuntutan perlu kepada oleh sebagai juga "
    "adalah ialah kami saya mereka hak buat membuat dapat daripada selepas sebelum".split())
ENGLISH = frozenset(
    "the and you your to of for in is are must with not be or this that will on at as have has can "
    "should please contact keep bring all days pay paid claim employer salary wages need your".split())
WORD = re.compile(r"[a-z]+")


def _count(text):
    words = WORD.findall(text.lower())
    return sum(w in MALAY for w in words), sum(w in ENGLISH for w in words)


def wrong_language(text, lang):
    """True when text is mostly Malay for an English reply, or mostly English for a Malay reply."""
    if lang not in ("en", "ms") or not text:
        return False
    ms, en = _count(text)
    if lang == "en":
        return ms >= 3 and ms > en
    return en >= 3 and en > ms


LABELS = {
    "en": {"deadline": "Deadline", "steps": "Next steps", "where": "Where to go"},
    "ms": {"deadline": "Tarikh akhir", "steps": "Langkah seterusnya", "where": "Ke mana"},
}


def rebuild(lang, headline, plan, agency_name):
    """HAK AKU summary from the deadline headline, the first three plan steps and the agency name."""
    t = LABELS.get(lang, LABELS["en"])
    steps = [x.get("step", "").strip().rstrip(".") for x in plan[:3] if x.get("step")]
    parts = ["HAK AKU: " + t["deadline"] + ": " + headline.strip()]
    if steps:
        parts.append(t["steps"] + ": " + "; ".join(f"{i}) {x}" for i, x in enumerate(steps, 1)) + ".")
    if agency_name:
        parts.append(t["where"] + ": " + agency_name.strip().rstrip(".") + ".")
    return " ".join(parts)[:700]

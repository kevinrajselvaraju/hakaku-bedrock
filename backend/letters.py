"""Letter templates: the structure the model must follow for the draft letter.

The templates hold structure only. Law comes from facts/, never from here.
The choice is made in plain code before the model is called.
"""
import os
import re

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")

WAGES = r"\b(salary|wages?|unpaid|not (been )?paid|gaji|upah|belum (di)?bayar)\b"
DISMISSAL = r"\b(fired|dismiss\w*|sacked|terminat\w*|dipecat|dibuang kerja|diberhentikan|ditamatkan)\b"
DEPOSIT = r"\bdeposit\b"
BY_AREA = {"consumer": "consumer_refund", "privacy": "pdpa_access",
           "police": "legal_aid", "family": "legal_aid", "land": "legal_aid"}


def pick(area, situation):
    """Return the template name for this area and description."""
    def has(pattern):
        return re.search(pattern, situation, re.I) is not None

    if area in ("work", "unsure") and has(WAGES):
        return "unpaid_wages"
    if area in ("work", "unsure") and has(DISMISSAL):
        return "dismissal_reasons"
    if area in ("renting", "unsure") and has(DEPOSIT):
        return "deposit_refund"
    return BY_AREA.get(area, "complaint_cover")


def load(name, lang):
    # Templates exist in English and Malay; other languages follow the English structure.
    lang = lang if lang in ("en", "ms") else "en"
    with open(os.path.join(TEMPLATE_DIR, f"{name}.{lang}.md"), encoding="utf-8") as f:
        return f.read().strip()


def instruction(area, situation, lang):
    """Text added to the system prompt."""
    return (
        "\n\nLETTER STRUCTURE\n"
        "Use this structure for the letter field. Keep its order and keep every [PLACEHOLDER] exactly as written, "
        "in capitals and square brackets: the person fills each one in on the page. Replace a placeholder only when "
        "the situation states that exact detail (for example an amount the person gave). Never write a gap in round "
        "brackets, never write a date as 2026-11-16, and never choose a reply-by date: [REPLY BY] stays as it is and "
        "the app fills it in. Write the letter in the answer language. Change the recipient wording or subject only if "
        "the facts show this structure does not fit the case. Do not add any law that is not in the verified facts.\n"
        f"<template>\n{load(pick(area, situation), lang)}\n</template>"
    )


REPLY_DAYS = 7
# Gaps a model may still write in round brackets, turned into the square-bracket placeholders the page knows.
GAPS = (
    (r"\((?:reply[^()]*|date[^()]*\d+\s+days[^()]*|[^()]*7 days from today[^()]*|tarikh balasan[^()]*)\)", "[REPLY BY]"),
    (r"\((?:salary )?period\)|\(tempoh\)", "[SALARY PERIOD]"),
    (r"\((?:unpaid )?amount(?: in RM)?\)|\(jumlah\)", "[AMOUNT RM]"),
    (r"\(job title\)|\(jawatan\)", "[JOB TITLE]"),
    (r"\(date of dismissal\)|\(tarikh pemecatan\)", "[DATE OF DISMISSAL]"),
    (r"\(purchase date\)|\(tarikh belian\)", "[PURCHASE DATE]"),
    (r"\(move-out date\)|\(tarikh pindah\)", "[MOVE OUT DATE]"),
)


def finish(text, today, lang="en"):
    """Fill [REPLY BY] with a date worked out here (today + 7 days) and turn leftover round-bracket gaps into placeholders."""
    import datetime as dt

    import deadlines
    text = text if isinstance(text, str) else ""
    for pattern, placeholder in GAPS:
        text = re.sub(pattern, placeholder, text, flags=re.I)
    return text.replace("[REPLY BY]", deadlines.fmt(today + dt.timedelta(days=REPLY_DAYS), lang))

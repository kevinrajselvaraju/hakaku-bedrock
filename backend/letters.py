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
        "Use this structure for the letter field. Keep its order and keep every [PLACEHOLDER] exactly as written. "
        "Replace the guidance in (round brackets) with details from the situation, or leave a short blank line "
        "'______' if unknown. Write the letter in the answer language. Change the recipient wording or subject only if the facts show this structure does "
        "not fit the case. Do not add any law that is not in the verified facts.\n"
        f"<template>\n{load(pick(area, situation), lang)}\n</template>"
    )

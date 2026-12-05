"""Plain-code helpers around /analyze: clarifying questions, attachment checks,
extracted-field cleaning and document checklists. No model calls here.
zh and ta strings: machine-translated, pending native review.
"""
import base64
import binascii
import json
import os
import re

import deadlines

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "checklists.json"), encoding="utf-8") as f:
    CHECKLISTS = json.load(f)


def checklist(issue_type, lang):
    return [item[lang] for item in CHECKLISTS.get(issue_type, CHECKLISTS["other"])]


# ---- clarifying questions ----
PLACE = re.compile(
    r"\[Location:|\b(sabah|sarawak|peninsular|semenanjung|selangor|johor|kuala lumpur|penang|pulau pinang|perak|kedah|"
    r"kelantan|terengganu|pahang|melaka|negeri sembilan|perlis|putrajaya|kuching|kota kinabalu)\b|沙巴|砂拉越|西马|"
    r"சபா|சரவாக்|தீபகற்ப", re.I)
DISMISSED = re.compile(r"\b(fired|dismiss\w*|sacked|terminat\w*|dipecat|dibuang kerja|diberhentikan|ditamatkan)\b|解雇|பணிநீக்க", re.I)
AMOUNT = re.compile(r"\[Amount:|\bRM\s?\d|马币|令吉|ரிங்கிட்", re.I)

QUESTIONS = {
    "location": {"en": "Where do you work?", "ms": "Di mana anda bekerja?", "zh": "您在哪里工作？", "ta": "நீங்கள் எங்கே வேலை செய்கிறீர்கள்?"},
    "event_date": {"en": "What date were you dismissed?", "ms": "Pada tarikh berapa anda dipecat?", "zh": "您是哪一天被解雇的？", "ta": "எந்தத் தேதியில் பணிநீக்கம் செய்யப்பட்டீர்கள்?"},
    "amount_rm": {"en": "How much money is involved (RM)?", "ms": "Berapa jumlah wang terlibat (RM)?", "zh": "涉及多少钱（RM）？", "ta": "எவ்வளவு பணம் (RM)?"},
}
PLACES = {"en": ["Peninsular", "Sabah", "Sarawak"], "ms": ["Semenanjung", "Sabah", "Sarawak"],
          "zh": ["西马", "沙巴", "砂拉越"], "ta": ["தீபகற்பம்", "சபா", "சரவாக்"]}


def needs(area, situation, exact, lang):
    """Up to three questions about key facts that are missing."""
    keys = []
    if area == "work" and not PLACE.search(situation):
        keys.append("location")
    if area == "work" and exact is None and DISMISSED.search(situation):
        keys.append("event_date")
    if area == "consumer" and not AMOUNT.search(situation):
        keys.append("amount_rm")
    out = []
    for key in keys[:3]:
        options = []
        if key == "location":
            options = [{"value": v, "label": label}
                       for v, label in zip(("Peninsular", "Sabah", "Sarawak"), PLACES[lang])]
        out.append({"key": key, "question": QUESTIONS[key][lang], "options": options})
    return out


# ---- attachments ----
KINDS = {  # media type -> (Converse block, format, first bytes, size limit)
    "image/jpeg": ("image", "jpeg", b"\xff\xd8\xff", 3_700_000),
    "application/pdf": ("document", "pdf", b"%PDF-", 2 * 1024 * 1024),
}


def content_block(attachment):
    """The Converse content block for a valid attachment, else None."""
    if not isinstance(attachment, dict) or attachment.get("media_type") not in KINDS:
        return None
    block, fmt, magic, limit = KINDS[attachment["media_type"]]
    data = attachment.get("data")
    if not isinstance(data, str) or not data or len(data) > limit * 4 // 3 + 4:
        return None
    try:
        raw = base64.b64decode(data, validate=True)
    except (binascii.Error, ValueError):
        return None
    if len(raw) > limit or not raw.startswith(magic):
        return None
    body = {"format": fmt, "source": {"bytes": raw}}
    if block == "document":
        body["name"] = "attachment"
    return {block: body}


PARTY = ["employer", "landlord", "seller", "bank", "government", "other"]
DOCUMENT = ["dismissal_letter", "payslip", "tenancy_agreement", "receipt", "notice", "other"]


def clean_fields(d, today):
    """Only dates, a number and fixed choices come back, so no document text can leak through."""
    d = d if isinstance(d, dict) else {}
    event = deadlines.parse_date(d.get("event_date"), today)
    notice = deadlines.parse_notice_end(d.get("notice_end_date"), today)
    amount = d.get("amount_rm")
    if isinstance(amount, bool) or not isinstance(amount, (int, float)) or not 0 < amount < 1e9:
        amount = None
    return {
        "event_date": event.isoformat() if event else "",
        "notice_end_date": notice.isoformat() if notice else "",
        "amount_rm": round(amount, 2) if amount is not None else None,
        "other_party_type": d.get("other_party_type") if d.get("other_party_type") in PARTY else "other",
        "document_type": d.get("document_type") if d.get("document_type") in DOCUMENT else "other",
    }

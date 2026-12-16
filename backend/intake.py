"""Plain-code helpers around /analyze: clarifying questions, attachment checks,
extracted-field cleaning and document checklists. No model calls here.
zh and ta strings: machine-translated, pending native review.
"""
import base64
import binascii
import html
import io
import json
import os
import re
import zipfile
import zlib

import deadlines

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "checklists.json"), encoding="utf-8") as f:
    CHECKLISTS = json.load(f)


def checklist(issue_type, lang):
    return [item[lang] for item in CHECKLISTS.get(issue_type, CHECKLISTS["other"])]


STOP = frozenset("a an the your you my of to for and or with from in on at by is are be any all copy copies "
                 "yang dan atau anda saya dari dengan untuk di ke pada semua salinan".split())


def _tokens(text, lang):
    text = (text or "").lower()
    if lang == "zh":
        return {c for c in text if "一" <= c <= "鿿"}
    return {w for w in re.findall(r"\w+", text) if w not in STOP and len(w) > 1}


def similar(a, b, lang="en"):
    """True when two checklist lines are about the same thing (most of the shorter one's words are in the other)."""
    ta, tb = _tokens(a, lang), _tokens(b, lang)
    if not ta or not tb:
        return False
    return len(ta & tb) / min(len(ta), len(tb)) >= 0.5


def evidence(fixed, extra, lang="en"):
    """One evidence checklist: the fixed items first, then the model's documents that repeat none of them."""
    out = list(fixed)
    for item in extra:
        if item and not any(similar(item, have, lang) for have in out):
            out.append(item)
    return out[:14]


# ---- clarifying questions ----
PLACE = re.compile(
    r"\[Location:|\b(sabah|sarawak|peninsular|semenanjung|selangor|johor|kuala lumpur|penang|pulau pinang|perak|kedah|"
    r"kelantan|terengganu|pahang|melaka|negeri sembilan|perlis|putrajaya|kuching|kota kinabalu)\b|沙巴|砂拉越|西马|"
    r"சபா|சரவாக்|தீபகற்ப", re.I)
DISMISSED = re.compile(r"\b(fired|dismiss\w*|sacked|terminat\w*|dipecat|dibuang kerja|diberhentikan|ditamatkan)\b|解雇|பணிநீக்க", re.I)
# Code, not only the model, decides that a story is about a dismissal (it is added to the deadlines).
DISMISSAL = re.compile(
    r"\b(fired|sacked|dismissed|dismissal|terminated|let go|laid off|dipecat|diberhentikan|dibuang kerja|ditamatkan|dihentikan kerja)\b"
    r"|let me go|解雇|开除|辞退|炒鱿鱼|被炒|பணிநீக்க|வேலையிலிருந்து நீக்க", re.I)


# "my subscription was terminated" needs a work word too, and "would not let me go" is never a dismissal.
NOT_LET_GO = re.compile(r"(?:\bnot|n['’]t|\bnever)\s+let (?:me )?go\b", re.I)
WORK = re.compile(r"\b(jobs?|work\w*|employ\w*|boss|salary|wages|staff|office|kerja|majikan|gaji|bos)\b|雇|老板|工作|上班|வேலை|முதலாளி", re.I)


def dismissed(text):
    text = NOT_LET_GO.sub("", text or "")
    return any(m.group(0).lower() != "terminated" or WORK.search(text) for m in DISMISSAL.finditer(text))


AMOUNT = re.compile(r"\[Amount:|\bRM\s?\d|马币|令吉|ரிங்கிட்", re.I)

QUESTIONS = {
    "location": {"en": "Where do you work?", "ms": "Di mana anda bekerja?", "zh": "您在哪里工作？", "ta": "நீங்கள் எங்கே வேலை செய்கிறீர்கள்?"},
    "event_date": {"en": "What date were you dismissed?", "ms": "Pada tarikh berapa anda dipecat?", "zh": "您是哪一天被解雇的？", "ta": "எந்தத் தேதியில் பணிநீக்கம் செய்யப்பட்டீர்கள்?"},
    "amount_rm": {"en": "How much money is involved (RM)?", "ms": "Berapa jumlah wang terlibat (RM)?", "zh": "涉及多少钱（RM）？", "ta": "எவ்வளவு பணம் (RM)?"},
}
PLACES = {"en": ["Peninsular", "Sabah", "Sarawak"], "ms": ["Semenanjung", "Sabah", "Sarawak"],
          "zh": ["西马", "沙巴", "砂拉越"], "ta": ["தீபகற்பம்", "சபா", "சரவாக்"]}


REGION_WORDS = (
    ("Sabah", re.compile(r"\bsabah\b|\bkota kinabalu\b|沙巴|சபா", re.I)),
    ("Sarawak", re.compile(r"\bsarawak\b|\bkuching\b|砂拉越|சரவாக்", re.I)),
    ("Peninsular", re.compile(r"\b(peninsular|semenanjung|selangor|johor|kuala lumpur|penang|pulau pinang|perak|kedah|"
                              r"kelantan|terengganu|pahang|melaka|negeri sembilan|perlis|putrajaya)\b|西马|தீபகற்ப", re.I)),
)


def region(situation):
    """"Sabah", "Sarawak" or "Peninsular" when the text names exactly one of them, else "".

    The form's own answer arrives as "[Location: X]" and wins over words in the text.
    """
    chosen = re.search(r"\[Location: (Peninsular|Sabah|Sarawak)\]", situation)
    if chosen:
        return chosen.group(1)
    found = [name for name, pattern in REGION_WORDS if pattern.search(situation)]
    return found[0] if len(found) == 1 else ""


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
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
MAX_DOCX_XML = 5_000_000  # unpacked size; a small file can unpack into gigabytes
DOCX_PARTS = re.compile(r"<w:t(?:\s[^<>]*)?>([^<]*)</w:t>|(</w:p>|<w:br/>|<w:tab/>)")


def docx_text(raw):
    """The words in a Word (.docx) file, or "" when it cannot be read.

    The tags are matched directly instead of parsing the XML, so entity tricks have nothing to expand.
    """
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z, z.open("word/document.xml") as f:
            xml = f.read(MAX_DOCX_XML + 1)
        if len(xml) > MAX_DOCX_XML:
            return ""
        xml = xml.decode("utf-8")
    except (zipfile.BadZipFile, zlib.error, KeyError, ValueError, OSError, RuntimeError, NotImplementedError, EOFError):
        return ""
    text = "".join(words if not gap else " " if gap == "<w:tab/>" else "\n"
                   for words, gap in DOCX_PARTS.findall(xml))
    return re.sub(r"\n\s*\n", "\n", html.unescape(text)).strip()


KINDS = {  # media type -> (Converse block, format, first bytes, size limit)
    "image/jpeg": ("image", "jpeg", b"\xff\xd8\xff", 3_700_000),
    "application/pdf": ("document", "pdf", b"%PDF-", 2 * 1024 * 1024),
    DOCX: ("text", "docx", b"PK", 2 * 1024 * 1024),
}


def content_block(attachment):
    """The Converse content block for a valid attachment, else None.

    A Word file is unpacked here, so its block holds plain text and the file itself is not sent on.
    """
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
    if block == "text":
        text = docx_text(raw)
        return {"text": text} if text else None
    body = {"format": fmt, "source": {"bytes": raw}}
    if block == "document":
        body["name"] = "attachment"
    return {block: body}


PARTY = ["employer", "landlord", "seller", "bank", "government", "other"]
DOCUMENT = ["dismissal_letter", "payslip", "tenancy_agreement", "receipt", "notice", "other"]


def clean_fields(d, today):
    """Dates, a number and fixed choices. Free text is never taken from here."""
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

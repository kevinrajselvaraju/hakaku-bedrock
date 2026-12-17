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
    """Text added to the system prompt: the model writes one short paragraph, code builds the rest of the letter."""
    return (
        "\n\nLETTER PARAGRAPH\n"
        "The letter field is ONE paragraph of at most 70 words: what happened, in the order it happened, in plain neutral "
        "words, using only details the person gave (dates and amounts exactly as given). "
        + ("Write it in Bahasa Malaysia. " if lang in ("zh", "ta") else "")
        + "The app builds the rest of the formal letter around it. Never write a greeting, a sign-off, a [PLACEHOLDER], a "
        "threat, a promise of the outcome, an Act name or a section number in it. If the situation gives no usable details, "
        "leave the field empty."
    )


REPLY_DAYS = 7
FORBIDDEN = re.compile(
    r"without prejudice|letter of demand|legal action will|final notice|we will sue|i will sue|you will win|"
    r"tanpa prejudis|surat tuntutan|tindakan undang-undang akan|notis akhir|saya akan saman|anda akan menang", re.I)
LAW_TALK = re.compile(r"\b[A-Z][\w']*(?: [A-Z][\w']*)* (?:Act|Ordinance|Code) \d{4}|\bAkta [A-Z]\w*(?: [A-Z]\w*)* \d{4}|"
                      r"\bss?\.\s?\d+|\b(?:[Ss]ection|[Ss]eksyen) \d+")
LAW_LINE = {"en": "I respectfully draw your attention to {cites}, which I understand to be relevant to this matter.",
            "ms": "Dengan hormatnya saya ingin menarik perhatian pihak tuan/puan kepada {cites}, yang saya fahami berkaitan dengan perkara ini."}
NO_LAW = {"en": "I would be grateful if you could confirm your position on this matter in writing.",
          "ms": "Saya amat menghargai sekiranya pihak tuan/puan dapat mengesahkan pendirian pihak tuan/puan secara bertulis."}
NO_AGENCY = {"en": "the relevant government agency", "ms": "agensi kerajaan yang berkenaan"}
PLACEHOLDER = re.compile(r"\[[A-Z][A-Z0-9 /_]{1,40}\]")


ROUND_GAP = re.compile(r"\([^()]*\b(?:date|period|amount|title|reply|days|tarikh|tempoh|jumlah|jawatan)\b[^()]*\)", re.I)


def sanitize(text):
    """Keep only sentences with no threat, no promise of the outcome and no Act name or section: law comes from the facts."""
    text = text if isinstance(text, str) else ""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    kept = [x for x in sentences if x and not FORBIDDEN.search(x) and not LAW_TALK.search(x) and not PLACEHOLDER.search(x) and not ROUND_GAP.search(x)]
    return " ".join(kept)[:700]


def law_paragraph(rights, sources, lang):
    """Built in code: only the Act and section of the facts the answer cites. The answer's own sentences are advice to the
    person ("you may..."), so they never go into a letter addressed to the other party."""
    titles = {x["id"]: x["title"] for x in sources}
    cites = list(dict.fromkeys(titles[i] for right in rights[:3] for i in right.get("fact_ids", []) if i in titles))
    if not cites:
        return NO_LAW[lang]
    joined = cites[0] if len(cites) == 1 else "; ".join(cites[:-1]) + (" and " if lang == "en" else " dan ") + cites[-1]
    return LAW_LINE[lang].format(cites=joined)


OPTIONAL = re.compile(r"^(\s*)\?\? ?")
NUMBERED = re.compile(r"^(?:#|\d+)\. ")
LETTERED = re.compile(r"^(\s+)\(([a-z])\) ")


def tidy(text, drop=True):
    """Drop optional ('?? ') lines that still hold a [PLACEHOLDER] (when drop), remove the marker from the others, and
    number the paragraphs and (a), (b) lists again so there are no gaps. The page runs the same steps on what the person typed."""
    out, skip_blank, first = [], False, None
    for line in text.split("\n"):
        if skip_blank and not line.strip():
            skip_blank = False
            continue
        skip_blank = False
        marker = OPTIONAL.match(line)
        if marker:
            line = marker.group(1) + line[marker.end():]
            if drop and PLACEHOLDER.search(line):
                skip_blank = not line.startswith(" ")
                continue
        out.append(line)
    number, letter = 0, 0
    for n, line in enumerate(out):
        found = NUMBERED.match(line)
        if found:
            if first is None:
                first = int(re.match(r"\d+", line).group()) if line[0].isdigit() else 1
            number += 1
            out[n] = f"{first + number - 1}. " + line[found.end():]
            letter = 0
        elif LETTERED.match(line):
            out[n] = LETTERED.sub(lambda m: f"{m.group(1)}({chr(97 + letter)}) ", line, count=1)
            letter += 1
        elif not line.strip():
            letter = 0
    return "\n".join(out).strip()


def build(name, facts, data, today, lang):
    """The formal letter: the template, today's date, the app's own details, the law paragraph from cited facts, and the
    model's one short paragraph. zh and ta users get the letter in Bahasa Malaysia (the page adds a note in their language)."""
    import datetime as dt

    import deadlines
    lang = "en" if lang == "en" else "ms"
    text = load(name, lang)
    facts = sanitize(facts)
    text = text.replace("{FACTS}", facts or "{FACTS}").replace("{LAW}", law_paragraph(data.get("rights", []), data.get("sources", []), lang))
    if not facts:
        text = re.sub(r"\n[^\n]*#\. \n", "", text.replace("{FACTS}", ""))  # no paragraph from the model: no gap left behind
    fills = {"[DATE]": deadlines.fmt(today, lang), "[REPLY BY]": deadlines.fmt(today + dt.timedelta(days=REPLY_DAYS), lang)}
    fills["[AGENCY NAME]"] = data.get("agency", {}).get("name") or NO_AGENCY[lang]
    if data.get("documents"):
        fills["[DOCUMENTS LIST]"] = "; ".join(data["documents"])
    for key, value in fills.items():
        text = text.replace(key, value)
    return tidy(text, drop=False)


TITLE_SMALL = {"for", "of", "the", "under", "to", "and", "on", "about", "in", "bagi", "di", "dan", "yang", "kepada", "terhadap", "atau", "pada"}


def to_email(letter):
    """The letter as email text, made by code: {"subject", "body"}. No sender block, date, recipient or reference."""
    lines = letter.split("\n")
    subject_at = next((n for n, x in enumerate(lines) if re.match(r"(RE|PER): ", x)), None)
    close_at = next((n for n, x in enumerate(lines) if x in ("Yours faithfully,", "Yang benar,")), None)
    if subject_at is None or close_at is None:
        return {"subject": "", "body": letter}
    def title(piece):  # capitals become Title Case; a [PLACEHOLDER] and anything the person typed stay as they are
        return " ".join(w if not w.isupper() or len(w) < 2 else (w.lower() if w.lower() in TITLE_SMALL else w.capitalize())
                        for w in piece.split(" "))

    subject = "".join(x if x.startswith("[") else title(x)
                      for x in re.split(r"(\[[^\]]+\])", re.sub(r"^(RE|PER): ", "", lines[subject_at])))
    subject = subject[:1].upper() + subject[1:]
    tel = next((re.match(r"Tel: (.*?)(?:\s{2,}|$)", x).group(1) for x in lines[:6] if x.startswith("Tel: ")), "")
    salutation = next(n for n, x in enumerate(lines) if x in ("Dear Sir/Madam,", "Tuan/Puan,"))
    body = [x for n, x in enumerate(lines[salutation:close_at + 1]) if salutation + n != subject_at]
    body = re.sub(r"\n{3,}", "\n\n", "\n".join(body))
    tail = lines[close_at + 1:]
    dots = next((n for n, x in enumerate(tail) if x.startswith("....")), -1)
    name = tail[dots + 1].strip("()") if dots >= 0 and dots + 1 < len(tail) else ""
    ic = tail[dots + 2] if dots >= 0 and dots + 2 < len(tail) else ""
    enclosed = next((x for x in tail if x.startswith(("Enclosures:", "Lampiran:"))), "")
    sign = "\n".join(x for x in (name, ic, f"Tel: {tel}" if tel else "") if x)
    attach = enclosed.replace("Enclosures:", "Attachments:")
    return {"subject": subject, "body": f"{body}\n{sign}\n\n{attach}".strip()}


"""Hides personal details in text: before it reaches the model, and in the words read back from a file.

This runs in our own code, so it holds even when the Bedrock Guardrail is off. It is pattern matching,
not a guarantee. It cannot look inside photos or PDFs, and it finds a name or an address only when it
is labelled, follows a title, uses bin, binti, a/l or a/p, or has a street word with a house number or
postcode. Other names get through.
"""
import re

_GAP = r"[ .\-‐-―]"  # what people and word processors put between groups of digits
_WORD = r"[A-Z][\w'’-]{0,30}"
_LINK = r"(?:(?i:bin|binti|bte|a/l|a/p|s/o|d/o)(?![\w/]))"
_STREET = r"(?i:jalan|jln|lorong|lrg|persiaran|lebuh|taman|kampung|kg)\b\.?"

# Order matters: the more specific shapes first, so a longer pattern is not half-eaten.
# A rule with a group keeps what the group matched, and replaces only what follows it.
RULES = (
    # The lengths are capped: without a limit, a long run with no "@" takes quadratic time.
    ("[EMAIL]", re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8}")),
    ("[IC NUMBER]", re.compile(r"(?<!\d)\d{6}" + _GAP + r"?\d{2}" + _GAP + r"?\d{4}(?!\d)")),
    ("[CARD NUMBER]", re.compile(r"(?<![\d.,])(?:\d{4}[ -]){3}\d{1,7}(?!\d)|(?<![\d.,])\d{4}[ -]\d{6}[ -]\d{5}(?!\d)")),
    ("[PASSPORT NUMBER]", re.compile(
        r"(?:(?<=passport)|(?<=pasport)|(?<=护照))"
        r"([\s:.#]{0,5}(?:(?:no|number|nombor)\b[\s:.#]{0,5})?)[A-Z]{0,2}\d{6,9}(?!\d)", re.I)),
    ("[PASSPORT NUMBER]", re.compile(r"(?<![A-Za-z0-9])[AHK]\d{8}(?![A-Za-z0-9])")),
    ("[PHONE]", re.compile(r"(?<![\w.,])(?:\+?60" + _GAP + r"?|0)\d{1,2}" + _GAP + r"?\d{3,4}" + _GAP + r"?\d{4}(?!\d)")),
    ("[PHONE]", re.compile(r"(?<![\w+])\+\d{1,3}(?:" + _GAP + r"?\d{2,5}){2,4}(?!\d)")),
    # Digits written after a word for "account", with or without spaces or dashes.
    ("[ACCOUNT NUMBER]", re.compile(
        r"(?:(?<=account)|(?<=acc)|(?<=akaun)|(?<=a/c)|(?<=账号)|(?<=账户))"
        r"([\s:.#]*(?:(?:no|number|nombor)\b[\s:.#]*)?)\d(?:[ -]?\d){6,17}(?!\d)", re.I)),
    # Any other long run of digits. Amounts and dates are shorter or contain separators.
    ("[ACCOUNT NUMBER]", re.compile(r"(?<![\d.,])\d{9,18}(?![\d]|[.,]\d)")),
    # Labelled lines, as on letters, payslips and forms.
    ("[NAME]", re.compile(
        r"^([ \t]*(?i:full name|employee name|tenant name|name|nama penuh|nama pekerja|nama penyewa|nama|姓名)"
        r"[ \t]{0,5}[:：][ \t]{0,5})[^\n,;\[]{2,80}", re.M)),
    ("[ADDRESS]", re.compile(
        r"^([ \t]*(?i:home address|address|alamat rumah|alamat|地址)[ \t]{0,5}[:：][ \t]{0,5})[^\n\[]{4,160}", re.M)),
    # Street lines. The town and state after the postcode stay, because the law differs by state.
    ("[ADDRESS]", re.compile(
        r"(?:\b(?i:no|lot|unit)\b\.? ?[\w/-]{1,10}, ?)?\b" + _STREET + r"[^\n;]{0,80}?(?<!\d)\d{5}(?!\d)")),
    ("[ADDRESS]", re.compile(
        r"\b(?i:no|lot|unit)\b\.? ?\d[\w/-]{0,9}, ?" + _STREET + r"(?: [A-Z0-9][\w/'-]{0,20}){1,5}")),
    # Names that carry bin, binti, a/l or a/p.
    ("[NAME]", re.compile(
        r"(?<![\w'])(?:" + _WORD + r"[ \t]+){1,5}" + _LINK + r"(?:[ \t]+" + _WORD + r"){1,5}")),
    # Names after a title. "Tuan" is left out: "Tuan Rumah" means landlord.
    ("[NAME]", re.compile(
        r"\b((?:Encik|ENCIK|En\.|Puan|PUAN|Pn\.|Cik|CIK|Mr|MR|Mrs|MRS|Ms|Madam|Mdm|Dr|Datuk|Dato'|Datin)\.?[ \t]+)"
        + _WORD + r"(?:[ \t]+(?:" + _LINK + r"[ \t]+)?" + _WORD + r"){0,4}")),
)


def mask(text):
    for label, pattern in RULES:
        text = pattern.sub(lambda m, label=label: (m.group(1) if m.groups() else "") + label, text)
    return text

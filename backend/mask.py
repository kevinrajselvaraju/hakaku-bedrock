"""Hides identity numbers, phone numbers, emails and bank account numbers before text reaches the model.

This runs in our own code, so it holds even when the Bedrock Guardrail is off. It cannot look inside
photos or PDFs, and it does not hide names or addresses.
"""
import re

# Order matters: the more specific shapes first, so a longer pattern is not half-eaten.
RULES = (
    # The lengths are capped: without a limit, a long run with no "@" takes quadratic time.
    ("[EMAIL]", re.compile(r"[\w.+-]{1,64}@[\w-]{1,63}(?:\.[\w-]{1,63}){1,8}")),
    ("[IC NUMBER]", re.compile(r"(?<!\d)\d{6}[ -]?\d{2}[ -]?\d{4}(?!\d)")),
    ("[PHONE]", re.compile(r"(?<![\w.,])(?:\+?60[ -]?|0)\d{1,2}[ -]?\d{3,4}[ -]?\d{4}(?!\d)")),
    # Digits written after a word for "account", with or without spaces or dashes.
    ("[ACCOUNT NUMBER]", re.compile(
        r"(?:(?<=account)|(?<=acc)|(?<=akaun)|(?<=a/c)|(?<=账号)|(?<=账户))"
        r"([\s:.#]*(?:(?:no|number|nombor)\b[\s:.#]*)?)\d(?:[ -]?\d){6,17}(?!\d)", re.I)),
    # Any other long run of digits. Amounts and dates are shorter or contain separators.
    ("[ACCOUNT NUMBER]", re.compile(r"(?<![\d.,])\d{9,18}(?![\d]|[.,]\d)")),
)


def mask(text):
    for label, pattern in RULES:
        text = pattern.sub(lambda m, label=label: (m.group(1) if m.groups() else "") + label, text)
    return text

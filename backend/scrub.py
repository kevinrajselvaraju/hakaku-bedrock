"""Removes phone numbers and web addresses that the verified facts do not contain."""
import re

PHONES = (
    re.compile(r"(?<![\w-])(?:\+?60[\s.-]?|0)\d{1,2}(?:[\s.-]?\d{3,4}){2}(?![\w-])"),
    re.compile(r"(?<![\w-])\+(?!60)\d{1,3}(?:[\s.-]?\d{2,5}){2,4}(?![\w-])"),  # foreign numbers
    re.compile(r"(?<![\w-])1[\s-]?[38]00(?:[\s-]?\d{2,4}){1,3}(?![\w-])"),
)
# Short hotline numbers are only recognised after a word that means "call".
SHORT = re.compile(r"((?:\bcall|\bhotline|\bdial|\btalian|\bhubungi|\btelefon|热线|拨打|致电)\W{0,3})(\d{3,6})(?![\w-])", re.I)
# A web address: with a scheme or www, any "name.tld/path", or a bare name ending in a common ending.
URL = re.compile(
    r"(?:https?://|www\.)[^\s<>()\[\]]+"
    r"|(?<![@\w.-])(?:[a-z0-9-]+\.)+(?:[a-z]{2,24}/[^\s<>()\[\]]*"
    r"|(?:com|org|net|gov|edu|my|ly|me|io|xyz|info|biz|co|top|site|online|link|click|shop|app|sg|uk|cc|ws|ru|cn|tk)"
    r"(?![\w-]|\.\w))", re.I)
BLANK = "______"
# Any XML or HTML style tag, such as </whatsapp> or <b>. The model sometimes leaks one; [PLACEHOLDERS] use square brackets.
TAG = re.compile(r"</?[A-Za-z][\w:-]*(?:\s[^<>]{0,80})?/?>")


def _digits(text):
    return re.sub(r"\D", "", text)


def _address(url):
    return re.sub(r"^(?:https?://)?(?:www\.)?", "", url.lower()).rstrip("/.,;:!?*'\"")


class Scrubber:
    def __init__(self, allowed_text):
        # Whole addresses and their host names. A part of an allowed address is not itself allowed.
        self.addresses = {_address(m.group(0)) for m in URL.finditer(allowed_text)}
        self.addresses |= {a.split("/")[0] for a in self.addresses}
        self.numbers = {_digits(m.group(0)) for p in PHONES for m in p.finditer(allowed_text)}
        self.numbers |= set(re.findall(r"(?<![\w.,-])\d{3,6}(?![\w-]|[.,]\d)", allowed_text)) | {"999"}

    def __call__(self, value):
        """Clean a string, or every string inside a list or dict."""
        if isinstance(value, dict):
            return {k: self(v) for k, v in value.items()}
        if isinstance(value, list):
            return [self(v) for v in value]
        if not isinstance(value, str):
            return value

        value = TAG.sub("", value)

        def url(m):
            found = m.group(0)
            if _address(found) in self.addresses:
                return found
            return BLANK + found[len(found.rstrip(".,;:")):]

        value = URL.sub(url, value)
        for pattern in PHONES:
            value = pattern.sub(lambda m: m.group(0) if _digits(m.group(0)) in self.numbers else BLANK, value)
        return SHORT.sub(lambda m: m.group(0) if m.group(2) in self.numbers else m.group(1) + BLANK, value)

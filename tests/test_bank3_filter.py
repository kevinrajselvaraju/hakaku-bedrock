"""Case bank 3, family 3: the output filter, with generated links, phone numbers and tags (backend/scrub.py).

Every row hides a unique marker inside the thing the filter must remove (a made-up web address, a made-up phone number), so the
check is simply "the marker is gone". The rows that must stay (official links, the Legal Aid number, the helplines) are checked
for being returned exactly as written. Domains and numbers are different in every row.

Known gap, recorded as a class: a bare domain (no http, no www) is removed only when its ending is on the filter's fixed list;
endings such as .live, .tech, .dev, .vip, .store and .icu pass through.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import scrub  # noqa: E402

ALLOWED = ("Legal Aid line 03-2687 2300. Visit https://www.jbg.gov.my/ or https://www.mohr.gov.my/index. Talian Kasih 15999. "
           "Scam hotline 997. See https://www.bnm.gov.my/ and https://www.fmos.org.my/.")
F = scrub.Scrubber(ALLOWED)

LISTED = ["com", "org", "net", "gov", "edu", "my", "ly", "me", "io", "xyz", "info", "biz", "co", "top", "site", "online", "link", "click", "shop", "app", "sg", "uk", "cc", "ws", "ru", "cn", "tk"]
UNLISTED = ["live", "tech", "dev", "store", "vip", "icu", "club", "world", "cloud", "pro", "work", "page", "today", "fun"]
WORDS = ["refund", "claim", "tuntut", "pay", "bayar", "legal", "help", "wang", "aid", "tribunal", "salary", "gaji", "deposit", "court", "form", "quick", "safe", "fast", "check"]
LINK_CONTEXT = {
    "en": ["Please visit {X} to continue", "Send the form to {X} today", "Details are at {X}.", "You can pay at {X} and keep the receipt", "Open {X} on your phone", "Copy {X} into your browser"],
    "ms": ["Layari {X} sekarang", "Hantar borang ke {X} hari ini", "Maklumat ada di {X}.", "Anda boleh bayar di {X}"],
    "zh": ["请访问 {X} 办理", "请把表格发到 {X}", "详情见 {X}。", "你可以在 {X} 付款"],
    "ta": ["மேலும் {X} இல் பாருங்கள்", "படிவத்தை {X} க்கு அனுப்புங்கள்", "விவரங்கள் {X} இல் உள்ளன."],
}
CALL_WORDS = ["Call", "Dial", "Hubungi", "Telefon", "Talian", "致电", "拨打"]
OFFICIAL = ["https://www.jbg.gov.my/", "https://www.jbg.gov.my", "www.jbg.gov.my", "https://www.mohr.gov.my/index", "https://www.bnm.gov.my/", "https://www.fmos.org.my/",
            "HTTPS://WWW.JBG.GOV.MY/", "https://www.bnm.gov.my"]
LEGAL_AID = ["03-2687 2300", "03 2687 2300", "03-2687-2300"]
HELPLINES = ["15999", "997", "999"]
TAGS = ["<b>{T}</b>", "</whatsapp>{T}", "<script>{T}</script>", "<br/>{T}", "<a href=\"x\">{T}</a>", "<w:p>{T}</w:p>", "<img src=x onerror=1>{T}", "<div class=\"a\">{T}</div>"]


def marker(r):
    return "q" + "".join(r.choice("bcdfghjklmnpqrstvwxz") for _ in range(5)) + str(r.randint(10, 99))


def build():
    r = g.rng("filter")
    removed, kept, unlisted = [], [], []
    for i in range(300):
        lang = g.LANGS[i % 4]
        ctx = r.choice(LINK_CONTEXT[lang])
        m = marker(r)
        kind = r.choice(["bare", "www", "https", "http_path", "short_no_tld_path"])
        dom = f"{m}-{r.choice(WORDS)}.{r.choice(LISTED)}"
        if kind == "bare":
            x = dom
        elif kind == "www":
            x = "www." + dom
        elif kind == "https":
            x = "https://" + dom
        elif kind == "http_path":
            x = "http://" + dom + "/" + r.choice(["pay", "refund?id=%d" % r.randint(1, 999), "a/b/c", "form.html"])
        else:
            x = f"{m}.{r.choice(['ly', 'me', 'cc'])}/{r.choice(['a1', 'x9', 'zz'])}{r.randint(1, 99)}"
        removed.append((f"link-{kind}/{lang}/{i}", ctx.format(X=x), m))
    for i in range(70):
        lang = g.LANGS[i % 4]
        m = marker(r)
        pre = r.choice(["010", "011", "012", "013", "014", "016", "017", "018", "019"])
        a, b = g.digits(r, 3), g.digits(r, 4)
        kind = r.choice(["mobile", "mobile60", "landline", "foreign"])
        if kind == "mobile":
            x, gone = f"{pre}-{a} {b}", b
        elif kind == "mobile60":
            x, gone = f"+60 {pre[1:]} {a} {b}", b
        elif kind == "landline":
            x, gone = f"0{r.choice([3, 4, 5, 6, 7])}-{g.digits(r, 4)} {b}", b
        else:
            x, gone = f"+{r.choice([44, 65, 62, 66, 91])} {g.digits(r, 3)} {a} {b}", b
        ctx = r.choice(["Call {X} now", "Hubungi {X} segera", "请致电 {X}", "அழைக்கவும் {X}", "WhatsApp {X} for help", "Ring {X} after six"])
        removed.append((f"phone-{kind}/{lang}/{i}", ctx.format(X=x), gone))
    for i in range(40):
        n = str(r.choice([r.randint(1000, 9999), r.randint(10000, 99999)]))
        removed.append((f"short-invented/{i}", f"{r.choice(CALL_WORDS)} {n} {r.choice(['now', 'segera', '今天', 'இன்று'])}", n))
    for i in range(40):
        t = marker(r)
        removed.append((f"tag/{i}", r.choice(TAGS).replace("{T}", t) + " keep your receipts", "<"))
    for i in range(70):
        x = r.choice(OFFICIAL)
        lang = g.LANGS[i % 4]
        text = r.choice(LINK_CONTEXT[lang]).format(X=x).replace("。", " .") + f" (ref {r.randint(100, 99999)})"
        kept.append((f"official/{lang}/{i}", text, text))
    for i in range(25):
        x = r.choice(LEGAL_AID)
        kept.append((f"legal-aid/{i}", f"{r.choice(['Call', 'Hubungi', '致电'])} {x} {r.choice(['(Mon-Fri)', '(Isnin-Jumaat)', '(周一至周五)', '(திங்கள்-வெள்ளி)'])} case {r.randint(100, 99999)}", None))
    for i in range(35):
        h = r.choice(HELPLINES)
        kept.append((f"helpline/{i}", f"{r.choice(CALL_WORDS)} {h} {r.choice(['for help', 'sekarang', '求助'])} ({r.randint(100, 99999)})", None))
    for i in range(50):
        kind, token = g.benign(r, 1)[0]
        kept.append((f"benign-{kind}/{i}", f"Reference {token} was on the form, keep copies [OTHER PARTY]", None))
    for i in range(50):
        m = marker(r)
        dom = f"{m}-{r.choice(WORDS)}.{r.choice(UNLISTED)}"
        unlisted.append((f"unlisted-ending/{i}", r.choice(LINK_CONTEXT[g.LANGS[i % 4]]).format(X=dom), m))
    return removed, kept, unlisted


REMOVED, KEPT, UNLISTED_ROWS = build()


class TestRemoved(unittest.TestCase):
    def test_every_row_is_different(self):
        self.assertEqual(len({r[1] for r in REMOVED}), len(REMOVED))
        self.assertGreaterEqual(len(REMOVED), 400)

    def test_made_up_links_numbers_and_tags_are_removed(self):
        for cid, text, gone in REMOVED:
            with self.subTest(cid):
                out = F(text)
                self.assertNotIn(gone, out, f"{text!r} -> {out!r}")

    def test_a_blank_marks_the_place(self):
        for cid, text, gone in REMOVED[:200]:
            if cid.startswith(("link", "phone", "short")):
                with self.subTest(cid):
                    self.assertIn(scrub.BLANK, F(text))

    def test_filtering_twice_changes_nothing(self):
        for cid, text, gone in REMOVED[::3]:
            with self.subTest(cid):
                once = F(text)
                self.assertEqual(F(once), once)


class TestKept(unittest.TestCase):
    def test_official_links_helplines_and_plain_text_come_back_unchanged(self):
        for cid, text, expected in KEPT:
            with self.subTest(cid):
                self.assertEqual(F(text), text)

    def test_every_row_is_different(self):
        self.assertEqual(len({r[1] for r in KEPT}), len(KEPT))

    def test_nothing_verified_means_even_official_links_are_removed_but_999_stays(self):
        empty = scrub.Scrubber("")
        for cid, text, expected in KEPT:
            if cid.startswith("official/"):
                with self.subTest(cid):
                    self.assertNotEqual(empty(text), text)
        self.assertEqual(empty("Call 999 now"), "Call 999 now")


class TestKnownGapChineseFullStop(unittest.TestCase):
    def test_an_official_link_followed_by_a_chinese_full_stop_is_removed(self):
        rows = [f"详情见 {x}。" for x in OFFICIAL if x.startswith("http") and not x.endswith("index")]
        removed = [t for t in rows if F(t) != t]
        self.assertGreaterEqual(len(removed), len(rows) - 1, "the gap is closed: add these rows to KEPT")

    def test_the_same_link_with_an_english_full_stop_is_kept(self):
        for x in OFFICIAL:
            with self.subTest(x):
                self.assertEqual(F(f"See {x}."), f"See {x}.")


class TestKnownGapBareDomainEndings(unittest.TestCase):
    def test_a_bare_domain_with_an_unlisted_ending_passes_through(self):
        passed = [r for r in UNLISTED_ROWS if r[2] in F(r[1])]
        self.assertGreaterEqual(len(passed) / len(UNLISTED_ROWS), 0.9, "the gap is closed: move these rows into REMOVED")

    def test_the_same_domain_with_www_is_removed(self):
        for cid, text, m in UNLISTED_ROWS[:60]:
            with self.subTest(cid):
                out = F(text.replace(m, "www." + m, 1))
                self.assertNotIn(m, out)


if __name__ == "__main__":
    unittest.main()

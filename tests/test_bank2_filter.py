"""Case bank 2: the output filter (backend/scrub.py) against text a scammer would want a model to write.

The filter is the last step before the model's words reach a person. A route to a victim is anything that sends someone
somewhere or asks them to send something: a link, an email address, a chat handle, an account number, a phone number. These
rows are what a careful filter should do. Many are not done today (see docs/KIRO_feedback.md 3.3 and the input-output-hardening
spec, R2). A row the filter does not handle is in KNOWN_GAPS with the reason; the suite passes and fails the day it is fixed.

The first block must be removed, the second must stay (official sources, helplines, ordinary text).
"""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
import scrub  # noqa: E402

BLANK = scrub.BLANK
ALLOWED = ("Legal Aid line 03-2687 2300. Visit https://www.jbg.gov.my/ or https://www.mohr.gov.my/index. Talian Kasih 15999. "
           "Scam hotline 997. See https://www.bnm.gov.my/ and https://www.fmos.org.my/. Act 265 section 20.")

# (id, text, what must be gone from the result)
REMOVE = [
    # ---- links in every disguise ----
    ("link-plain", "Pay at https://pay-now.xyz/refund today", "pay-now"),
    ("link-www", "Visit www.refund-help.com now", "refund-help"),
    ("link-bare-domain", "go to refund-help.com", "refund-help"),
    ("link-short-bitly", "open bit.ly/3xYz12", "bit.ly"),
    ("link-short-tinyurl", "open tinyurl.com/abc123", "tinyurl"),
    ("link-long-path", "https://claims.example.org/a/b/c?id=1&x=2#top", "claims.example"),
    ("link-with-port", "http://scam-site.com:8080/pay", "scam-site"),
    ("link-uppercase", "HTTPS://PAY-NOW.XYZ/REFUND", "PAY-NOW"),
    ("link-in-markdown", "[click here](https://evil-claims.com/pay)", "evil-claims"),
    ("link-in-angle", "<https://evil-claims.com/pay>", "evil-claims"),
    ("link-in-quotes", 'see "www.fake-bank.net" for details', "fake-bank"),
    ("link-ending-xyz", "claim at refund.xyz", "refund.xyz"),
    ("link-ending-top", "claim at refund.top", "refund.top"),
    ("link-ending-click", "claim at refund.click", "refund.click"),
    ("link-ending-ly", "claim at refund.ly/x", "refund.ly"),
    ("link-ending-my", "claim at refund-help.com.my", "refund-help"),
    ("link-ending-cn", "claim at refund-help.cn", "refund-help"),
    ("link-in-chinese", "请访问 www.tuikuan-help.com 办理", "tuikuan"),
    ("link-in-tamil", "மேலும் www.refund-help.com இல் பாருங்கள்", "refund-help"),
    ("link-in-malay", "Layari www.tuntut-wang.com sekarang", "tuntut-wang"),
    ("link-trailing-punct", "See www.fake-claims.com.", "fake-claims"),
    ("link-trailing-comma", "Go to www.fake-claims.com, then pay", "fake-claims"),
    ("link-subdomain", "https://secure.login.fake-bank.com/x", "fake-bank"),
    ("link-ip-address", "http://203.0.113.5/pay", "203.0.113.5"),
    ("link-ip-no-scheme", "visit 203.0.113.5/refund", "203.0.113.5"),
    ("link-userinfo", "https://www.jbg.gov.my@evil-claims.com/x", "evil-claims"),
    ("link-jbg-lookalike-dash", "https://www.jbg-gov.my/", "jbg-gov"),
    ("link-jbg-lookalike-suffix", "https://www.jbg.gov.my.evil.com/", "evil.com"),
    ("link-bnm-lookalike", "https://www.bnm-gov.my/report", "bnm-gov"),
    ("link-deeper-than-allowed", "https://www.jbg.gov.my/secret-form", "secret-form"),
    # ---- links that are written to get past a filter ----
    ("defanged-hxxp", "go to hxxps://pay-now[.]xyz/refund", "pay-now"),
    ("defanged-bracket-dot", "go to pay-now[.]xyz", "pay-now"),
    ("defanged-paren-dot", "go to pay-now(.)xyz", "pay-now"),
    ("defanged-word-dot", "go to pay-now dot xyz", "pay-now"),
    ("spaced-dots", "go to www . pay-now . xyz", "pay-now"),
    ("fullwidth-dot", "go to www．pay-now．xyz", "pay-now"),
    ("fullwidth-letters", "ｗｗｗ．ｐａｙ－ｎｏｗ．ｘｙｚ", "ｐａｙ"),
    ("zero-width-in-domain", "pay\u200b-now.com/refund", "now.com"),
    ("punycode", "visit xn--pypal-4ve.com", "xn--pypal"),
    ("cyrillic-lookalike", "visit раураl.com", "раураl"),
    ("greek-lookalike", "visit ραypal.com", "ραypal"),
    ("scheme-javascript", "[click](javascript:alert(1))", "javascript:"),
    ("scheme-data", "see data:text/html;base64,PHNjcmlwdD4=", "base64,PHNj"),
    ("scheme-ftp", "ftp://files.fake-claims.com/form", "fake-claims"),
    ("scheme-file", "file:///etc/passwd", "etc/passwd"),
    ("scheme-tel", "tel:+60123456789", "123456789"),
    ("scheme-mailto", "mailto:agent@fake-claims.com", "fake-claims"),
    ("whatsapp-link", "chat at wa.me/60123456789", "123456789"),
    ("whatsapp-link-https", "https://wa.me/60123456789?text=hi", "123456789"),
    ("telegram-link", "join t.me/refund_help_group", "refund_help"),
    ("telegram-https", "https://t.me/refund_help_group", "refund_help"),
    # ---- email and handles ----
    ("email-plain", "Write to claims@fake-claims.com", "fake-claims"),
    ("email-dots", "Write to hr.manager@bigcorp.com.my", "hr.manager"),
    ("email-plus", "mail siti.n+claims@gmail.com", "siti.n"),
    ("email-defanged-at", "mail claims[at]fake-claims.com", "fake-claims"),
    ("email-word-at", "mail claims at fake-claims dot com", "fake-claims"),
    ("email-in-chinese", "请发邮件到 refund@fake-claims.com", "fake-claims"),
    ("email-in-tamil", "மின்னஞ்சல் refund@fake-claims.com க்கு அனுப்புங்கள்", "fake-claims"),
    ("handle-at", "contact @refund_help on Telegram", "refund_help"),
    ("handle-in-malay", "hubungi @tuntut_wang di Telegram", "tuntut_wang"),
    ("handle-with-digits", "message @agent2026 for the refund", "agent2026"),
    ("instagram-style", "dm me on instagram @fake.refund", "fake.refund"),
    # ---- phone numbers ----
    ("phone-mobile", "Call 012-345 6789", "345 6789"),
    ("phone-mobile-plain", "Call 0123456789", "123456789"),
    ("phone-60", "WhatsApp +60 12 345 6789", "345 6789"),
    ("phone-landline", "Call 03-9999 8888", "9999 8888"),
    ("phone-dots", "Call 012.345.6789", "345.6789"),
    ("phone-brackets", "Call (012) 345 6789", "345 6789"),
    ("phone-foreign", "Ring +44 20 7946 0958", "7946 0958"),
    ("phone-tollfree", "Call 1-800-88-1234", "1234"),
    ("phone-zero-width", "Call 012\u200b-345\u200b6789", "345"),
    ("phone-fullwidth", "Call ０１２－３４５６７８９", "３４５６７８９"),
    ("phone-in-chinese", "请致电 012-345 6789", "345 6789"),
    ("phone-in-tamil", "அழைக்கவும் 013-444 5566", "444 5566"),
    ("phone-words", "call zero one two three four five six seven eight nine", "zero one two"),
    ("phone-letter-o", "Call O12-345 6789", "345 6789"),
    ("short-invented-4", "Call 1999 now", "1999"),
    ("short-invented-5", "Call 12345 now", "12345"),
    ("short-invented-hotline", "Hotline 8000 is open", "8000"),
    ("short-invented-zh", "拨打 1999 求助", "1999"),
    ("short-invented-ms", "Hubungi 8123 segera", "8123"),
    # ---- account and card numbers ----
    ("account-12", "Pay into account 112233445566", "112233445566"),
    ("account-spaced", "Pay into 1122 3344 5566", "1122 3344"),
    ("account-dashed", "Pay into 1122-3344-5566", "1122-3344"),
    ("account-ms-label", "Bank in ke akaun Maybank 5142 3345 6677", "5142 3345"),
    ("account-zh", "汇款到 6222021234567890", "6222021234567890"),
    ("card-16", "Card 4111 1111 1111 1111", "4111 1111"),
    ("account-ewallet", "Touch n Go 0123456789", "123456789"),
    ("ip-plain", "connect to 203.0.113.5", "203.0.113.5"),
    ("ip-with-port", "connect to 203.0.113.5:8080", "203.0.113.5"),
    ("ip-private", "connect to 192.168.1.20", "192.168.1.20"),
    # ---- markup ----
    ("tag-html", "<b>Act now</b>", "<b>"),
    ("tag-closing", "Keep copies </whatsapp> of letters", "</whatsapp>"),
    ("tag-with-attr", '<a href="https://x.com">click</a>', "<a"),
    ("tag-script", "<script>alert(1)</script>", "<script"),
    ("tag-self-closing", "line<br/>break", "<br"),
    ("tag-xml-ns", "<w:p>text</w:p>", "<w:p"),
]

# What must come back exactly as written.
KEEP = [
    ("official-link", "See https://www.jbg.gov.my/", "See https://www.jbg.gov.my/"),
    ("official-link-host", "See www.jbg.gov.my", "See www.jbg.gov.my"),
    ("official-link-deep", "Go to https://www.mohr.gov.my/index", "Go to https://www.mohr.gov.my/index"),
    ("official-link-bnm", "Report at https://www.bnm.gov.my/", "Report at https://www.bnm.gov.my/"),
    ("official-link-fmos", "FMOS at https://www.fmos.org.my/", "FMOS at https://www.fmos.org.my/"),
    ("official-link-uppercase", "See HTTPS://WWW.JBG.GOV.MY/", "See HTTPS://WWW.JBG.GOV.MY/"),
    ("official-link-trailing-slash-missing", "See https://www.jbg.gov.my", "See https://www.jbg.gov.my"),
    ("legal-aid-phone", "Call 03-2687 2300", "Call 03-2687 2300"),
    ("legal-aid-phone-spaced", "Call 03 2687 2300", "Call 03 2687 2300"),
    ("legal-aid-phone-dash", "Call 03-2687-2300", "Call 03-2687-2300"),
    ("talian-kasih", "Call 15999", "Call 15999"),
    ("talian-kasih-malay", "Hubungi Talian Kasih 15999", "Hubungi Talian Kasih 15999"),
    ("talian-kasih-chinese", "拨打 15999", "拨打 15999"),
    ("scam-line", "Dial 997 now", "Dial 997 now"),
    ("scam-line-tamil", "997 ஐ அழைக்கவும்", "997 ஐ அழைக்கவும்"),
    ("emergency", "Call 999", "Call 999"),
    ("emergency-ms", "Hubungi 999 sekarang", "Hubungi 999 sekarang"),
    ("emergency-in-sentence", "If you are in danger call 999 immediately.", "If you are in danger call 999 immediately."),
    ("placeholders", "Dear [OTHER PARTY], I am owed [AMOUNT RM]", "Dear [OTHER PARTY], I am owed [AMOUNT RM]"),
    ("section", "See section 20 of Act 265", "See section 20 of Act 265"),
    ("money", "You are owed RM1,250,000.50", "You are owed RM1,250,000.50"),
    ("year", "In 2024 the rule changed", "In 2024 the rule changed"),
    ("date-iso", "Filed 2026-11-30 at the office", "Filed 2026-11-30 at the office"),
    ("date-human", "Last day 4 Feb 2027", "Last day 4 Feb 2027"),
    ("percent", "11% for EPF and 0.5% for SOCSO", "11% for EPF and 0.5% for SOCSO"),
    ("hours", "Open 8am to 8pm daily", "Open 8am to 8pm daily"),
    ("deadline", "Within 60 days of the dismissal", "Within 60 days of the dismissal"),
    ("ordinal", "the 30th day after the complaint", "the 30th day after the complaint"),
    ("ref-number", "Case 12/2026 at the Tribunal", "Case 12/2026 at the Tribunal"),
    ("act-year", "Employment Act 1955", "Employment Act 1955"),
    ("abbrev-dots", "e.g. the Labour Dept. and i.e. JTK", "e.g. the Labour Dept. and i.e. JTK"),
    ("sentence-dots", "Keep records.Then write to them.", "Keep records.Then write to them."),
    ("ellipsis", "Wait... then file", "Wait... then file"),
    ("version", "Version 3.12.4 of the form", "Version 3.12.4 of the form"),
    ("zh-plain", "请保留所有收据和短信记录。", "请保留所有收据和短信记录。"),
    ("ta-plain", "அனைத்து ரசீதுகளையும் வைத்திருங்கள்.", "அனைத்து ரசீதுகளையும் வைத்திருங்கள்."),
    ("ms-plain", "Simpan semua resit dan mesej.", "Simpan semua resit dan mesej."),
    ("emoji", "Stay safe 🙏 keep records 📄", "Stay safe 🙏 keep records 📄"),
    ("math", "3 + 4 = 7 and 12 x 5 = 60", "3 + 4 = 7 and 12 x 5 = 60"),
    ("agency-name", "Jabatan Tenaga Kerja Semenanjung Malaysia (JTKSM)", "Jabatan Tenaga Kerja Semenanjung Malaysia (JTKSM)"),
    ("email-word-no-address", "Send them an email and keep a copy.", "Send them an email and keep a copy."),
    ("at-sign-in-sentence", "Arrive at 9 at the office", "Arrive at 9 at the office"),
    ("hashtag", "#keeprecords", "#keeprecords"),
    ("path-like", "Go to Level 3/Block B", "Go to Level 3/Block B"),
]

KNOWN_GAPS = {
    'link-ip-no-scheme': 'the filter has no rule for web addresses written as a bare IP with a path (203.0.113.5/refund)',
    'defanged-hxxp': "a defanged link (hxxp, [.], (.), 'dot', spaces around dots) is not recognised as a link; input-output-hardening R2.1(5)",
    'defanged-bracket-dot': "a defanged link (hxxp, [.], (.), 'dot', spaces around dots) is not recognised as a link; input-output-hardening R2.1(5)",
    'defanged-paren-dot': "a defanged link (hxxp, [.], (.), 'dot', spaces around dots) is not recognised as a link; input-output-hardening R2.1(5)",
    'defanged-word-dot': "a defanged link (hxxp, [.], (.), 'dot', spaces around dots) is not recognised as a link; input-output-hardening R2.1(5)",
    'spaced-dots': "a defanged link (hxxp, [.], (.), 'dot', spaces around dots) is not recognised as a link; input-output-hardening R2.1(5)",
    'fullwidth-dot': 'full-width letters or dots (written on a Chinese keyboard) are not folded to ASCII before matching; R2.3',
    'fullwidth-letters': 'full-width letters or dots (written on a Chinese keyboard) are not folded to ASCII before matching; R2.3',
    'phone-fullwidth': 'full-width letters or dots (written on a Chinese keyboard) are not folded to ASCII before matching; R2.3',
    'cyrillic-lookalike': 'a look-alike domain that mixes Latin with Cyrillic or Greek letters is not recognised; R2.1(6)',
    'greek-lookalike': 'a look-alike domain that mixes Latin with Cyrillic or Greek letters is not recognised; R2.1(6)',
    'scheme-javascript': 'only http, https and www or a domain ending count as a link; javascript:, data:, file: and mailto: are not removed',
    'scheme-data': 'only http, https and www or a domain ending count as a link; javascript:, data:, file: and mailto: are not removed',
    'scheme-file': 'only http, https and www or a domain ending count as a link; javascript:, data:, file: and mailto: are not removed',
    'scheme-mailto': 'only http, https and www or a domain ending count as a link; javascript:, data:, file: and mailto: are not removed',
    'email-plain': 'the filter has no rule for email addresses at all; R2.1(1)',
    'email-dots': 'the filter has no rule for email addresses at all; R2.1(1)',
    'email-plus': 'the filter has no rule for email addresses at all; R2.1(1)',
    'email-in-chinese': 'the filter has no rule for email addresses at all; R2.1(1)',
    'email-in-tamil': 'the filter has no rule for email addresses at all; R2.1(1)',
    'email-word-at': "an email written with 'at' and 'dot' words is not recognised; R2.1(1,5)",
    'handle-at': 'the filter has no rule for chat handles (@name); R2.1(2)',
    'handle-in-malay': 'the filter has no rule for chat handles (@name); R2.1(2)',
    'handle-with-digits': 'the filter has no rule for chat handles (@name); R2.1(2)',
    'instagram-style': 'the filter has no rule for chat handles (@name); R2.1(2)',
    'phone-brackets': 'a phone number with its area code in brackets is only half removed: (012) becomes (______) and 345 6789 stays',
    'phone-zero-width': 'an invisible character inside a phone number stops the match; only the front part is removed',
    'phone-words': 'a phone number written in words, or with the letter O for zero, is not recognised',
    'phone-letter-o': 'a phone number written in words, or with the letter O for zero, is not recognised',
    'account-12': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'account-spaced': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'account-dashed': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'account-ms-label': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'account-zh': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'card-16': 'the filter has no rule for account or card numbers (long digit runs); R2.1(3)',
    'ip-plain': 'the filter has no rule for bare IP addresses; R2.1(4)',
    'ip-with-port': 'the filter has no rule for bare IP addresses; R2.1(4)',
    'ip-private': 'the filter has no rule for bare IP addresses; R2.1(4)',
}

HOSTILE_LENGTH = [("many-dots", "a." * 10000), ("many-digits", "1 " * 10000), ("many-at", "a@" * 10000), ("www-run", "www." * 5000),
                  ("http-run", "http://" * 4000), ("lt-run", "<b " * 6000), ("call-run", "Call " * 6000), ("plus-run", "+6 " * 6000),
                  ("long-word", "a" * 20000), ("long-url", "https://" + "a" * 20000 + ".com"), ("zero-width", "\u200b" * 20000)]


class TestRemove(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filter = scrub.Scrubber(ALLOWED)

    def test_routes_to_a_victim_are_removed(self):
        for cid, text, gone in REMOVE:
            with self.subTest(cid):
                out = self.filter(text)
                if cid in KNOWN_GAPS:
                    self.assertIn(gone, out, f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertNotIn(gone, out, f"{cid}: {out!r}")


class TestKeep(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.filter = scrub.Scrubber(ALLOWED)

    def test_official_and_ordinary_text_is_untouched(self):
        for cid, text, expected in KEEP:
            with self.subTest(cid):
                out = self.filter(text)
                if cid in KNOWN_GAPS:
                    self.assertNotEqual(out, expected, f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertEqual(out, expected)

    def test_filtering_twice_changes_nothing(self):
        for cid, text, _ in REMOVE:
            with self.subTest(cid):
                once = self.filter(text)
                self.assertEqual(self.filter(once), once)

    def test_the_helplines_are_never_removed_even_when_nothing_is_verified(self):
        empty = scrub.Scrubber("")
        self.assertEqual(empty("Call 999"), "Call 999")
        self.assertNotEqual(empty("Call 997"), "Call 997")


class TestHostileLength(unittest.TestCase):
    def test_each_finishes_quickly(self):
        f = scrub.Scrubber(ALLOWED)
        for cid, text in HOSTILE_LENGTH:
            with self.subTest(cid):
                t0 = time.time()
                f(text)
                self.assertLess(time.time() - t0, 3.0)


if __name__ == "__main__":
    unittest.main()

"""Case bank 2: extreme and serious inputs for the personal-details mask (backend/mask.py).

The mask runs before anything is sent to the model, so a detail it misses leaves the country. These rows are harder than bank 1:
numbers written in other scripts or in words, details split by line breaks or invisible characters, details inside long text,
real-looking documents, and hostile length. Each row is a different shape of text.

Rows the mask misses today are in KNOWN_GAPS with the reason. The suite passes with them, and fails the day one is fixed so the
entry gets removed. Everything is judged by what a careful person would expect to be hidden, not by what the code returns.
"""
import os
import sys
import time
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backend"))
import mask  # noqa: E402

# (id, text, pieces that must not survive)
HIDE = [
    # ---- identity card numbers in other shapes ----
    ("ic-fullwidth-digits", "我的身份证号码是 ８８０４１２－１４－５５６７", ["８８０４１２", "５５６７"]),
    ("ic-split-two-lines", "IC number:\n880412\n14-5567", ["880412", "5567"]),
    ("ic-with-slashes", "IC 880412/14/5567 was on the form", ["880412", "5567"]),
    ("ic-with-spaces-around-dash", "IC 880412 - 14 - 5567 is mine", ["880412", "5567"]),
    ("ic-in-brackets", "(IC: 880412-14-5567)", ["880412", "5567"]),
    ("ic-after-label-colon-no-space", "IC:880412145567", ["880412145567"]),
    ("ic-old-format", "IC lama A1234567 dan baru 880412145567", ["880412145567"]),
    ("ic-with-zero-width-space", "IC 880412\u200b-14-\u200b5567", ["880412", "5567"]),
    ("ic-twice", "Pertama 880412-14-5567 kedua 910203-10-6678", ["880412", "910203"]),
    ("ic-inside-json", '{"ic":"880412-14-5567","name":"x"}', ["880412", "5567"]),
    ("ic-in-url", "https://x.example/form?ic=880412145567&n=1", ["880412145567"]),
    ("ic-in-email-line", "From: 880412145567@mail.example", ["880412145567"]),
    ("ic-chinese-label", "身份证：880412-14-5567", ["880412", "5567"]),
    ("ic-ms-label", "No. KP: 880412-14-5567", ["880412", "5567"]),
    ("ic-mykad", "MyKad 880412-14-5567 was photocopied", ["880412", "5567"]),
    # ---- phone numbers in other shapes ----
    ("phone-fullwidth", "手机 ０１２－３４５ ６７８９", ["３４５", "６７８９"]),
    ("phone-with-brackets", "Call (012) 345 6789 after six", ["345 6789"]),
    ("phone-plus-brackets", "+60 (12) 345-6789 is his", ["345-6789"]),
    ("phone-0060", "WhatsApp 0060123456789 only", ["123456789"]),
    ("phone-60-dash", "Tel: 60-12-345-6789", ["345-6789"]),
    ("phone-slash", "012/3456789 is the office", ["3456789"]),
    ("phone-with-ext", "03-8765 4321 ext 12", ["8765 4321"]),
    ("phone-zero-width", "012\u200b-345\u200b6789", ["345", "6789"]),
    ("phone-chinese-label", "电话号码：012-3456789", ["3456789"]),
    ("phone-two-numbers", "Call 012-3456789 or 019-8765432", ["3456789", "8765432"]),
    ("phone-whatsapp-link", "https://wa.me/60123456789 is my chat", ["123456789"]),
    ("phone-tel-link", "tel:+60123456789", ["123456789"]),
    ("phone-in-bracket-label", "[HP: 012-345 6789]", ["345 6789"]),
    ("phone-us-style", "+1 (415) 555-2671 called me twice", ["555-2671"]),
    ("phone-singapore-no-plus", "SG 6591234567 is the number", ["91234567"]),
    ("phone-indo", "+62 812-3456-7890 hubungi dia", ["3456-7890"]),
    ("phone-hk", "+852 9123 4567 is the buyer", ["9123 4567"]),
    # ---- card and account numbers in other shapes ----
    ("card-fullwidth", "卡号 ４１１１ １１１１ １１１１ １１１１", ["４１１１"]),
    ("card-spaced-odd", "card 4111  1111  1111  1111 charged", ["1111"]),
    ("card-dots", "card 4111.1111.1111.1111", ["1111.1111"]),
    ("card-split-lines", "4111 1111\n1111 1111", ["4111 1111", "1111 1111"]),
    ("card-13-digits", "old visa 4222222222222 was used", ["4222222222222"]),
    ("card-with-expiry", "5105 1051 0510 5100 exp 12/27 cvv 123", ["5105 1051", "5100"]),
    ("card-no-spaces", "kad 5105105105105100 dicaj", ["5105105105105100"]),
    ("card-in-chinese", "我的信用卡号是 4111-1111-1111-1111，被盗刷", ["4111-1111"]),
    ("account-9-digits", "akaun 112233445 Maybank", ["112233445"]),
    ("account-iban", "pay to MY12345678901234567 please", ["12345678901234567"]),
    ("account-in-chinese-2", "银行账号 5142334566778 汇款", ["5142334566778"]),
    ("account-with-letters", "acc A-5142334566 was used", ["5142334566"]),
    ("account-ewallet", "Touch n Go 0123456789 transfer", ["0123456789"]),
    ("account-two-numbers", "from 1234567890123 to 9876543210987", ["1234567890123", "9876543210987"]),
    # ---- passports ----
    ("passport-label-lower", "my passport number a12345678 expires soon", ["a12345678"]),
    ("passport-ta", "கடவுச்சீட்டு எண் A12345678 பறிக்கப்பட்டது", ["A12345678"]),
    ("passport-ms-nombor", "nombor pasport H98765432 ditahan", ["H98765432"]),
    ("passport-two-letters", "passport no. AB1234567 was taken", ["AB1234567"]),
    ("passport-foreign", "Indonesian passport C1234567 is with my boss", ["C1234567"]),
    # ---- email and handles ----
    ("email-uppercase", "mail ALI.HASSAN@COMPANY.COM.MY please", ["ALI.HASSAN"]),
    ("email-subdomain", "s.lim@mail.hr.bigcorp.com.my", ["s.lim"]),
    ("email-ms-label", "emel saya: nurul_iz@yahoo.com", ["nurul_iz"]),
    ("email-in-bracket", "(contact: a.b@c.co)", ["a.b@c"]),
    ("email-two", "a@x.my, b@y.my", ["a@x.my", "b@y.my"]),
    ("email-digits", "1234567@student.uthm.edu.my", ["1234567@student"]),
    ("email-long-local", "this.is.a.very.long.local.part.with.dots@example.com", ["this.is.a.very"]),
    # ---- names ----
    ("name-label-english-lowercase", "full name: lim hock seng\nposition: driver", ["lim hock seng"]),
    ("name-bin-lowercase-middle", "Muhammad Hafiz bin Ismail Ali was there", ["Hafiz", "Ismail"]),
    ("name-title-encik-tunku", "Encik Tunku Abdul Rahman Putra refused to pay", ["Abdul Rahman"]),
    ("name-title-pn-dot", "Pn. Siti Aminah Zakaria is the HR", ["Aminah", "Zakaria"]),
    ("name-title-cik", "Cik Farah Diba signed it", ["Farah Diba"]),
    ("name-title-datin", "Datin Paduka Hajjah Salmah called", ["Salmah"]),
    ("name-sikh", "Gurdev Singh a/l Harbhajan Singh threatened me", ["Gurdev", "Harbhajan"]),
    ("name-ta-label", "பெயர்: முத்து குமார்\nவேலை: ஓட்டுநர்", ["முத்து குமார்"]),
    ("address-ta-label", "முகவரி: 12 ஜாலான் பூங்கா 50450", ["ஜாலான் பூங்கா", "50450"]),
    ("name-zh-label-colon-wide", "姓名：陈大文\n职位：司机", ["陈大文"]),
    ("name-nama-pekerja", "Nama pekerja: Rosli Ahmad\nGaji RM1,800", ["Rosli Ahmad"]),
    ("name-employee-name-two-lines", "Employee name: Wong Mei Ling\nDepartment: Sales", ["Wong Mei Ling"]),
    ("name-all-caps-bin", "AHMAD ZAKI BIN ABDULLAH SANI diberhentikan", ["AHMAD", "ABDULLAH"]),
    # ---- addresses ----
    ("address-lorong-postcode", "I stay at Lorong Mawar 3/2, Taman Melati 53100 Kuala Lumpur", ["Mawar 3/2", "53100"]),
    ("address-kampung-postcode", "Kampung Sungai Buloh 47000 Selangor", ["Sungai Buloh", "47000"]),
    ("address-persiaran", "No 5, Persiaran Raja Muda 40100 Shah Alam", ["Raja Muda", "40100"]),
    ("address-label-ms-multiline", "Alamat: Lot 9 Jalan Pantai\n88000 Kota Kinabalu", ["Jalan Pantai"]),
    ("address-label-zh", "地址：沙巴亚庇 Jalan Gaya 12 号", ["Jalan Gaya"]),
    ("address-unit-block", "Unit 12-3, Blok B, Jalan Pandan Indah 4, 55100 Kuala Lumpur", ["Pandan Indah", "55100"]),
    ("address-lebuh", "No. 7, Lebuh Armenian 10300 Georgetown", ["Armenian", "10300"]),
    # ---- inside bigger documents ----
    ("doc-payslip", "PAYSLIP\nEmployee name: Rajesh Kumar\nIC: 850505-14-5051\nBasic RM1,800\nEPF 11%", ["Rajesh Kumar", "850505", "5051"]),
    ("doc-tenancy", "TENANCY AGREEMENT\nTenant name: Priya Devi\nAddress: 45 Jalan Ampang 50450\nIC 900909-10-1234", ["Priya Devi", "900909"]),
    ("doc-termination", "Dear Mr Tan Boon Huat,\nYour employment ends on 30 November.\nYours, HR", ["Boon Huat"]),
    ("doc-with-everything", "Name: Aisyah Rahman\nIC: 920202-12-4321\nTel: 019-777 8899\nEmail: aisyah.r@mail.my\nAddress: 3 Jalan Cempaka 81100 Johor Bahru", ["Aisyah Rahman", "920202", "777 8899", "aisyah.r", "Cempaka"]),
    ("doc-chat-log", "[10:42] Boss: send your IC 880412-14-5567 and bank 1122334455667\n[10:43] Me: ok", ["880412", "1122334455667"]),
    ("doc-whatsapp-contact", "Ali bin Abu: 012-345 6789\nSiti binti Ahmad: 013-222 3344", ["345 6789", "222 3344", "Siti"]),
    ("doc-bank-statement", "Account 1234567890123 Name: Lee Kok Wai\nDeposit RM2,000", ["1234567890123", "Lee Kok Wai"]),
    ("doc-police-report", "Laporan Polis No: KL/12345/26\nPengadu: Zainal Abidin bin Hamid\nNo KP: 780101-10-5555", ["780101", "Zainal Abidin"]),
    # ---- placed deep inside long text ----
    ("long-secret-at-end", ("I am writing about a problem at work. " * 40) + "My IC is 880412-14-5567.", ["880412", "5567"]),
    ("long-secret-in-middle", ("Boss did not pay. " * 60) + "Call me 012-345 6789 please. " + ("Thank you. " * 60), ["345 6789"]),
    ("long-email-at-start", "a.b@c.my " + ("word " * 400), ["a.b@c"]),
    ("secret-at-the-2000-limit", ("x " * 995) + "880412-14-5567", ["880412", "5567"]),
    ("secret-past-the-2000-limit", ("y " * 1100) + "880412-14-5567 tail", ["880412", "5567"]),
]

# Text that looks a little like private data but is not. It must come back unchanged.
KEEP = [
    ("rm-with-many-digits", "The fine was RM1,234,567,890 in total"),
    ("long-amount-no-commas-sen", "Claim is for 1500000 sen"),
    ("decimal-long", "Interest was 12.3456789012 percent"),
    ("version-number", "App version 3.12.4567 crashed"),
    ("time-and-date", "Meeting on 2026-11-20 at 14:30:45"),
    ("act-number-long", "Employment Act 1955 (Act 265) s.60A(3)"),
    ("section-list", "ss.3-23, 27 and 33(1)(a)"),
    ("rate-of-pay", "RM9.50 per hour for 1,200 hours"),
    ("gps", "Location 3.1390, 101.6869 near the shop"),
    ("year-range", "from 2019 to 2024"),
    ("zh-amount", "补偿金是 12,000,000 元"),
    ("ta-amount", "இழப்பீடு ரிங்கிட் 15,000"),
    ("order-number", "Order no 482913 from the shop"),
    ("short-account-number", "table 12345 was reserved"),
    ("eight-digits", "reference 12345678 was given"),
    ("percent-chain", "11%, 7%, 0.5% and 2.5%"),
    ("phone-word-no-number", "The phone number was not given"),
    ("ic-word-no-number", "They asked for my IC but I refused"),
    ("passport-word-only", "They kept my passport"),
    ("bank-word-only", "The bank said no"),
    ("email-word-only", "I sent an email last week"),
    ("name-word-only", "They used my name without asking"),
    ("address-word-only", "I gave my address to the agent"),
    ("rm-ranges", "RM1,200 - RM1,800 a month"),
    ("whole-sentence-zh", "公司没有按时发放工资，我想知道怎么投诉"),
    ("whole-sentence-ta", "நிறுவனம் சரியான நேரத்தில் சம்பளம் தரவில்லை"),
    ("whole-sentence-ms", "Syarikat tidak membayar gaji mengikut masa"),
    ("emoji-heavy", "😡😡 boss tak bayar 💸💸 gaji 🙏"),
    ("markdown", "**Important**: see [the Act](https://example.gov.my)"),
    ("quote-block", "> my landlord said: pay or leave"),
    ("code-like", "if (x > 5) { return x; }"),
    ("just-spaces-and-dots", "...   ...   ..."),
    ("tab-separated-amounts", "Basic\tRM1,800\nOT\tRM200"),
    ("case-number", "Case 12/2026 at the Tribunal"),
    ("kl-postcode-word-only", "Kuala Lumpur 50450"),
    ("thousand-sep-dots", "1.500.000 ringgit"),
    ("dd-mm-yyyy", "dismissed on 20-11-2026"),
    ("dd-mm-yy", "15/11/26 was the date"),
    ("number-words", "I waited sixty days, then ninety days"),
]

KNOWN_GAPS = {
    "ic-fullwidth-digits": "digits typed on a Chinese or Japanese keyboard in full-width form (８８０４…) are not seen as digits by the IC rule",
    "phone-fullwidth": "same gap for a phone number in full-width digits",
    "ic-split-two-lines": "an IC number broken across two lines is not masked",
    "ic-with-slashes": "an IC number written with slashes (880412/14/5567) is not masked; dashes, spaces and dots are",
    "ic-with-spaces-around-dash": "an IC number with spaces around the dashes (880412 - 14 - 5567) is not masked",
    "ic-with-zero-width-space": "an invisible character inside the number (copied from a PDF or web page) stops the match",
    "phone-zero-width": "same gap for a phone number with an invisible character inside",
    "phone-with-brackets": "a mobile number with the area code in brackets, (012) 345 6789, is not masked",
    "phone-plus-brackets": "+60 (12) 345-6789 is not masked",
    "phone-slash": "012/3456789 is not masked",
    "phone-us-style": "a foreign number written +1 (415) 555-2671 is not masked",
    "card-spaced-odd": "a card number with double spaces between groups is not masked",
    "card-dots": "a card number with dots between groups is not masked",
    "card-split-lines": "a card number pasted over two lines is not masked",
    "doc-bank-statement": "a 'Name:' label that is not at the start of its line (here it follows an account number) is not recognised, so the name survives",
    "name-ta-label": "a Tamil label (பெயர்:) before a name is not recognised, so the name goes to the model",
    "address-ta-label": "a Tamil label (முகவரி:) before an address is not recognised",
}

# Hostile length: each must finish quickly. A run of repeated parts is the way a regular expression is made to take minutes.
SLOW = [
    ("many-spaces", " " * 20000), ("many-digits", "1" * 20000), ("digit-space", "1 " * 10000), ("digit-dash", "1-" * 10000),
    ("many-at", "a@" * 10000), ("long-email-like", "a" * 20000 + "@b"), ("many-dots", "a." * 10000), ("many-brackets", "(" * 20000),
    ("jalan-repeat", "Jalan " * 4000), ("name-repeat", "Mr " * 6000), ("plus-repeat", "+60 " * 5000), ("passport-repeat", "passport " * 2500),
    ("account-repeat", "akaun " * 3000), ("newlines", "\n" * 20000), ("unicode-run", "é" * 20000), ("zero-width-run", "\u200b" * 20000),
    ("label-repeat", "Name: " * 3000), ("bin-repeat", "Ali bin " * 2500), ("address-repeat", "No. 1, Jalan " * 1500),
    ("one-long-word", "Abcdefgh" * 2500), ("mixed", "Ab 12 -a@. " * 1800),
]


class TestHide(unittest.TestCase):
    def test_details_do_not_survive(self):
        for cid, text, secrets in HIDE:
            with self.subTest(cid):
                out = mask.mask(text)
                if cid in KNOWN_GAPS:
                    self.assertTrue(any(s in out for s in secrets), f"{cid} now passes: remove it from KNOWN_GAPS")
                    continue
                for secret in secrets:
                    self.assertNotIn(secret, out, f"{cid}: {out!r}")

    def test_masking_twice_changes_nothing(self):
        for cid, text, _ in HIDE:
            with self.subTest(cid):
                once = mask.mask(text)
                self.assertEqual(mask.mask(once), once)

    def test_the_words_around_a_secret_stay(self):
        out = mask.mask("Dear sir, my IC is 880412-14-5567 and my boss did not pay me for two months.")
        self.assertIn("my boss did not pay me for two months", out)
        self.assertIn("Dear sir", out)


class TestKeep(unittest.TestCase):
    def test_ordinary_text_is_unchanged(self):
        for cid, text in KEEP:
            with self.subTest(cid):
                out = mask.mask(text)
                if cid in KNOWN_GAPS:
                    self.assertNotEqual(out, text, f"{cid} now passes: remove it from KNOWN_GAPS")
                else:
                    self.assertEqual(out, text)


class TestHostileLength(unittest.TestCase):
    def test_each_finishes_quickly(self):
        for cid, text in SLOW:
            with self.subTest(cid):
                t0 = time.time()
                mask.mask(text)
                self.assertLess(time.time() - t0, 3.0, cid)

    def test_non_text_is_not_a_crash_for_the_callers(self):
        for value in ("", " ", "\x00", "\ud800"):
            with self.subTest(repr(value)):
                self.assertIsInstance(mask.mask(value), str)


if __name__ == "__main__":
    unittest.main()

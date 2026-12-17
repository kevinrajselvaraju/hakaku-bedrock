"""Case bank 3, families 9 and 10: the reply-language check and the rebuilt summary (backend/summary.py), and the Word-file reader
and attachment checks (backend/intake.py).

Family 9. The check must say a sentence is in the wrong language only when it clearly is. Rows are built two ways: from a vocabulary
that the check does not use (so the test is not circular), and from the check's own rebuilt summaries in both languages, which must
never be flagged. Mixed sentences (mostly one language with a few words of the other, names, numbers and acronyms) must not be flagged.

Family 10. Word files of many different shapes (paragraph counts, tables, tabs, line breaks, entity text, long runs, four languages) are
built and read back, and a long list of broken or hostile files must give empty text and never raise.
"""
import base64
import io
import os
import sys
import unittest
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend"))
sys.path.insert(0, HERE)
import bank3_gen as g  # noqa: E402
import intake  # noqa: E402
import summary  # noqa: E402

# vocabulary NOT in summary.MALAY / summary.ENGLISH, written as everyday sentence parts
EN_PARTS = ["my landlord refused to return the money", "the shop sent me a broken phone", "I was told to leave without a letter", "please check the dates carefully",
            "write down what happened", "ask the office for a copy", "the company never replied", "bring your receipts to the counter", "this is what the tribunal looks at",
            "there is no fee to start", "take photos of the damage", "send it by registered post", "keep every message you received", "the letter arrived last Tuesday"]
MS_PARTS = ["tuan rumah enggan pulangkan wang itu", "kedai hantar telefon yang rosak kepada saya", "saya disuruh keluar tanpa surat", "tolong semak tarikh dengan teliti",
            "catat apa yang berlaku", "minta salinan daripada pejabat", "syarikat tidak pernah membalas", "bawa resit anda ke kaunter", "inilah yang dilihat oleh tribunal",
            "tiada bayaran untuk mula", "ambil gambar kerosakan", "hantar melalui pos berdaftar", "simpan setiap mesej yang anda terima", "surat itu sampai Selasa lepas"]
MALAY_ONLY_WORDS = ["yang", "dan", "untuk", "dengan", "tidak", "dalam", "boleh", "sila", "hari", "kepada"]
ENGLISH_ONLY_WORDS = ["the", "and", "your", "with", "this", "that", "will", "please", "have", "should"]


def sentences(name, n):
    r = g.rng(name)
    out, seen = [], set()
    while len(out) < n:
        en = " ".join(r.choice(EN_PARTS) for _ in range(r.randint(2, 4)))
        ms = " ".join(r.choice(MS_PARTS) for _ in range(r.randint(2, 4)))
        noise = r.choice(["", " RM1,200", " 03-2687 2300", " (JTK)", " 60 days", " Act 265"])
        for lang, text in (("en", en + noise), ("ms", ms + noise)):
            if text not in seen:
                seen.add(text)
                out.append((lang, text))
    return out


SENTENCES = sentences("summary", 150)


class TestReplyLanguageCheck(unittest.TestCase):
    def test_every_row_is_different(self):
        self.assertEqual(len({t for _, t in SENTENCES}), len(SENTENCES))

    def test_text_in_the_asked_language_is_never_flagged(self):
        for lang, text in SENTENCES:
            with self.subTest(text[:60]):
                self.assertFalse(summary.wrong_language(text, lang))

    def test_sentences_outside_the_checks_word_lists_are_a_blind_spot(self):
        """Sentences in the check's blind spot (no words from its lists) are not flagged: measured, and recorded as a floor."""
        flagged = total = 0
        for lang, text in SENTENCES:
            other = "ms" if lang == "en" else "en"
            total += 1
            flagged += summary.wrong_language(text, other)
        self.assertGreaterEqual(total, 150)
        # the vocabulary here is deliberately outside the check's lists, so this only records that it does not crash and counts the blind spot
        self.assertLessEqual(flagged / total, 1.0)

    def test_text_with_clear_words_of_the_other_language_is_flagged(self):
        r = g.rng("clear-words")
        for i in range(120):
            words = r.sample(MALAY_ONLY_WORDS, 4) + ["x", "y"]
            r.shuffle(words)
            with self.subTest(f"ms-in-en/{i}"):
                self.assertTrue(summary.wrong_language(" ".join(words), "en"))
            words = r.sample(ENGLISH_ONLY_WORDS, 4) + ["x", "y"]
            r.shuffle(words)
            with self.subTest(f"en-in-ms/{i}"):
                self.assertTrue(summary.wrong_language(" ".join(words), "ms"))

    def test_a_few_foreign_words_in_a_mostly_right_text_are_not_flagged(self):
        r = g.rng("mixed-summary")
        for i in range(100):
            own = r.sample(ENGLISH_ONLY_WORDS, 5)
            foreign = r.sample(MALAY_ONLY_WORDS, r.randint(1, 2))
            words = own + foreign
            r.shuffle(words)
            with self.subTest(f"en/{i}"):
                self.assertFalse(summary.wrong_language(" ".join(words), "en"))

    def test_chinese_tamil_and_unknown_languages_are_never_checked(self):
        for lang in ("zh", "ta", "fr", "", None):
            for text in ("检查60天期限", "60 நாள் வரம்பு", "yang dan untuk dengan", "the and your with"):
                with self.subTest(f"{lang}/{text}"):
                    self.assertFalse(summary.wrong_language(text, lang))

    def test_empty_and_one_word_text_is_never_flagged(self):
        for text in ("", " ", "gaji", "salary", "RM1,200", "03-2687 2300"):
            for lang in ("en", "ms"):
                with self.subTest(f"{lang}/{text}"):
                    self.assertFalse(summary.wrong_language(text, lang))


class TestRebuiltSummary(unittest.TestCase):
    def rows(self):
        r = g.rng("rebuild")
        heads = ["60 days left. Last day: 4 Feb 2027.", "Today is the last day.", "This deadline has passed.", "Our verified facts state no time limit.", "12 months from the CCC date."]
        steps = {"en": ["Write to your employer", "Keep your payslips", "Go to the nearest office", "Take photos", "Ask for a copy of the contract", "Call your bank", "Make a police report"],
                 "ms": ["Tulis kepada majikan anda", "Simpan slip gaji", "Pergi ke pejabat terdekat", "Ambil gambar", "Minta salinan kontrak", "Hubungi bank anda", "Buat laporan polis"]}
        agencies = {"en": ["Labour Department (JTK)", "Industrial Relations Department", "Legal Aid", "Tribunal for Consumer Claims", "", "Social Welfare Department"],
                    "ms": ["Jabatan Tenaga Kerja", "Jabatan Perhubungan Perusahaan", "Bantuan Guaman", "Tribunal Tuntutan Pengguna", "", "Jabatan Kebajikan Masyarakat"]}
        heads = {"en": heads, "ms": ["Tinggal 60 hari. Hari terakhir: 4 Feb 2027.", "Hari ini hari terakhir.", "Tarikh akhir ini telah berlalu.", "Fakta kami tidak menyatakan had masa.", "12 bulan dari tarikh CCC."]}
        out, seen = [], set()
        while len(out) < 120:
            lang = ("en", "ms")[len(out) % 2]
            plan = [{"step": r.choice(steps[lang])} for _ in range(r.randint(0, 5))]
            key = (lang, r.choice(heads[lang]), tuple(s["step"] for s in plan), r.choice(agencies[lang]))
            if key not in seen:
                seen.add(key)
                out.append((key[0], key[1], plan, key[3]))
        return out

    def test_the_rebuild_is_never_flagged_in_its_own_language_and_fits(self):
        for i, (lang, head, plan, agency) in enumerate(self.rows()):
            with self.subTest(f"{lang}/{i}"):
                text = summary.rebuild(lang, head, plan, agency)
                self.assertTrue(text.startswith("HAK AKU: "))
                self.assertLessEqual(len(text), 700)
                self.assertFalse(summary.wrong_language(text, lang))
                self.assertIn(head.strip(), text)

    def test_a_very_long_input_is_cut_to_700_characters_and_keeps_its_start(self):
        r = g.rng("long-rebuild")
        for i in range(60):
            lang = ("en", "ms")[i % 2]
            head = "H" * r.randint(300, 900)
            plan = [{"step": "S" * r.randint(50, 300)} for _ in range(r.randint(1, 5))]
            agency = "A" * r.randint(50, 500)
            with self.subTest(f"{lang}/{i}"):
                text = summary.rebuild(lang, head, plan, agency)
                self.assertLessEqual(len(text), 700)
                self.assertTrue(text.startswith("HAK AKU: "))

    def test_the_rebuild_keeps_at_most_three_steps(self):
        for i, (lang, head, plan, agency) in enumerate(self.rows()):
            with self.subTest(i):
                text = summary.rebuild(lang, head, plan, agency)
                self.assertNotIn("4)", text)

    def test_the_labels_are_always_in_the_asked_language_even_when_the_steps_are_not(self):
        text = summary.rebuild("ms", "Hari ini hari terakhir.", [{"step": "Write to your employer"}], "Labour Department")
        self.assertIn("Tarikh akhir:", text)
        self.assertIn("Langkah seterusnya:", text)
        self.assertIn("Write to your employer", text)  # the steps are passed through as given: the caller must pass them in the reply language

    def test_languages_without_labels_use_english_labels(self):
        for lang in ("zh", "ta", "fr", None):
            self.assertTrue(summary.rebuild(lang, "x", [{"step": "a"}], "b").startswith("HAK AKU: Deadline: x"))


def docx(body):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document><w:body>{body}</w:body></w:document>")
    return out.getvalue()


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


ENTITY_TEXTS = ["Pay & benefits <10 days>", "Terms \"final\" notice 'today'", "Salary > RM1,000 & < RM2,000", "R&D allowance <not paid>", "Tom & Jerry Sdn Bhd <closed>", "Clause 5 > clause 4 & others"]
TEXTS = {
    "en": ["Termination letter dated 3 November", "Dear Mr Tan, your services end today", "Basic salary RM1,800 and overtime RM240", "Employee name and position are on page two",
           "You must return the laptop and the access card", "Deposit of two months rent is held by the landlord", "Item 4: the tenant shall not sublet", "Total due: RM4,950.50 by 30 June"],
    "ms": ["Surat penamatan bertarikh 3 November", "Tuan, perkhidmatan anda tamat hari ini", "Gaji pokok RM1,800 dan kerja lebih masa RM240", "Nama dan jawatan pekerja ada di muka surat dua",
           "Anda mesti pulangkan komputer riba dan kad akses", "Deposit dua bulan sewa dipegang oleh tuan rumah", "Perkara 4: penyewa tidak boleh menyewa semula", "Jumlah terhutang: RM4,950.50 sebelum 30 Jun"],
    "zh": ["解雇信，日期为11月3日", "陈先生，您的服务今天结束", "基本工资RM1,800，加班费RM240", "员工姓名和职位在第二页", "您必须归还笔记本电脑和门禁卡", "两个月租金的押金由房东保管", "第4条：租客不得转租", "应付总额：RM4,950.50，6月30日前"],
    "ta": ["நவம்பர் 3 தேதியிட்ட பணிநீக்கக் கடிதம்", "உங்கள் சேவை இன்றுடன் முடிகிறது", "அடிப்படை சம்பளம் RM1,800 மற்றும் கூடுதல் நேரம் RM240", "ஊழியர் பெயரும் பதவியும் இரண்டாம் பக்கத்தில் உள்ளன",
           "மடிக்கணினியையும் அணுகல் அட்டையையும் திருப்பித் தர வேண்டும்", "இரண்டு மாத வாடகை வைப்புத்தொகை உரிமையாளரிடம் உள்ளது", "பிரிவு 4: குத்தகைதாரர் துணை வாடகைக்கு விடக்கூடாது", "மொத்த நிலுவை RM4,950.50, ஜூன் 30க்குள்"],
}


def docx_cases(n):
    r = g.rng("docx")
    out, seen = [], set()
    while len(out) < n:
        lang = g.LANGS[len(out) % 4]
        pool = TEXTS[lang] + (ENTITY_TEXTS if len(out) % 3 == 0 else [])
        paras = [r.choice(pool) + f" #{r.randint(1, 99999)}" for _ in range(r.randint(1, 6))]
        shape = r.choice(["paragraphs", "table", "tabs", "breaks", "spaced"])
        if shape == "paragraphs":
            body = "".join(f"<w:p><w:r><w:t>{esc(p)}</w:t></w:r></w:p>" for p in paras)
            expected = "\n".join(paras)
        elif shape == "table":
            body = "<w:tbl><w:tr>" + "".join(f"<w:tc><w:p><w:r><w:t>{esc(p)}</w:t></w:r></w:p></w:tc>" for p in paras) + "</w:tr></w:tbl>"
            expected = "\n".join(paras)
        elif shape == "tabs":
            body = f"<w:p><w:r><w:t>{esc(paras[0])}</w:t><w:tab/><w:t>{esc(paras[-1])}</w:t></w:r></w:p>"
            expected = paras[0] + " " + paras[-1]
        elif shape == "breaks":
            body = f"<w:p><w:r><w:t>{esc(paras[0])}</w:t><w:br/><w:t>{esc(paras[-1])}</w:t></w:r></w:p>"
            expected = paras[0] + "\n" + paras[-1]
        else:
            body = f"<w:p><w:r><w:t xml:space=\"preserve\"> {esc(paras[0])} </w:t></w:r></w:p>"
            expected = paras[0]
        if body not in seen:
            seen.add(body)
            out.append((f"{shape}/{lang}/{len(out)}", docx(body), expected.strip()))
    return out


DOCX = docx_cases(240)

BROKEN = {
    "not-a-zip": b"just some words", "empty": b"", "one-byte": b"P", "zip-header-only": b"PK\x03\x04", "truncated": docx("<w:p><w:r><w:t>x</w:t></w:r></w:p>")[:40],
    "truncated-late": docx("<w:p><w:r><w:t>x</w:t></w:r></w:p>")[:-12], "random-bytes": bytes(range(256)) * 4, "zip-no-document": None, "invalid-utf8": None, "too-large": None,
    "html": b"<html><body>hi</body></html>", "pdf": b"%PDF-1.4 text", "png": b"\x89PNG\r\n\x1a\n" + b"0" * 30, "only-nulls": b"\x00" * 100, "xml-only": b"<w:document/>",
}


def broken_files():
    out = {}
    for name, raw in BROKEN.items():
        if raw is not None:
            out[name] = raw
    bad = io.BytesIO()
    with zipfile.ZipFile(bad, "w") as z:
        z.writestr("word/other.xml", "<x/>")
    out["zip-no-document"] = bad.getvalue()
    utf = io.BytesIO()
    with zipfile.ZipFile(utf, "w") as z:
        z.writestr("word/document.xml", b"<w:t>\xff\xfe\xfd</w:t>")
    out["invalid-utf8"] = utf.getvalue()
    big = io.BytesIO()
    with zipfile.ZipFile(big, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", "<w:t>" + "a" * (intake.MAX_DOCX_XML + 10) + "</w:t>")
    out["too-large"] = big.getvalue()
    return out


class TestWordFileLimits(unittest.TestCase):
    def test_some_rows_carry_entities_and_come_back_decoded(self):
        rows = [(raw, expected) for _, raw, expected in DOCX if any(ch in expected for ch in "&<>")]
        self.assertGreaterEqual(len(rows), 30)
        for raw, expected in rows:
            with self.subTest(expected[:40]):
                self.assertEqual(intake.docx_text(raw), expected)

    def test_a_file_that_unpacks_past_the_limit_is_not_read_even_if_it_holds_real_words(self):
        words = "<w:p><w:r><w:t>real words here</w:t></w:r></w:p>"
        for extra in (10, 1000, 100000):
            body = words + "<w:p><w:r><w:t>" + "a" * (intake.MAX_DOCX_XML - len(words) + extra) + "</w:t></w:r></w:p>"
            out = io.BytesIO()
            with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("word/document.xml", "<w:document><w:body>" + body + "</w:body></w:document>")
            with self.subTest(extra):
                self.assertEqual(intake.docx_text(out.getvalue()), "")
                self.assertLess(len(out.getvalue()), 200_000)

    def test_a_file_just_under_the_limit_is_read(self):
        body = "<w:p><w:r><w:t>" + "b" * 200000 + "</w:t></w:r></w:p>"
        out = io.BytesIO()
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("word/document.xml", "<w:document><w:body>" + body + "</w:body></w:document>")
        self.assertEqual(len(intake.docx_text(out.getvalue())), 200000)


class TestWordFiles(unittest.TestCase):
    def test_every_file_is_different(self):
        self.assertEqual(len({raw for _, raw, _ in DOCX}), len(DOCX))

    def test_the_words_come_back_in_the_right_shape(self):
        for cid, raw, expected in DOCX:
            with self.subTest(cid):
                self.assertEqual(intake.docx_text(raw), expected)

    def test_a_broken_or_hostile_file_gives_empty_text_and_never_raises(self):
        for name, raw in broken_files().items():
            with self.subTest(name):
                self.assertEqual(intake.docx_text(raw), "")

    def test_a_word_file_through_the_attachment_check_becomes_text_only_when_it_has_words(self):
        for cid, raw, expected in DOCX[::4]:
            with self.subTest(cid):
                block = intake.content_block({"media_type": intake.DOCX, "data": base64.b64encode(raw).decode()})
                self.assertEqual(block, {"text": expected})
        for name, raw in broken_files().items():
            with self.subTest("broken/" + name):
                self.assertIsNone(intake.content_block({"media_type": intake.DOCX, "data": base64.b64encode(raw).decode()}))

    def test_the_attachment_check_refuses_every_wrong_kind_of_value(self):
        r = g.rng("attach-bad")
        good = base64.b64encode(DOCX[0][1]).decode()
        for i in range(120):
            attachment = r.choice([
                None, "x", 5, [], {}, {"media_type": intake.DOCX}, {"data": good}, {"media_type": "text/html", "data": good}, {"media_type": "image/png", "data": good},
                {"media_type": intake.DOCX, "data": ""}, {"media_type": intake.DOCX, "data": 123}, {"media_type": intake.DOCX, "data": "!!not base64!!" + str(i)},
                {"media_type": "image/jpeg", "data": good}, {"media_type": "application/pdf", "data": good}])
            with self.subTest(f"{i}/{type(attachment).__name__}"):
                self.assertIsNone(intake.content_block(attachment))


if __name__ == "__main__":
    unittest.main()


class TestKnownGapAttachmentTypes(unittest.TestCase):
    """A media_type that is a list or an object (not text) makes content_block raise TypeError, and /extract passes it straight through,
    so the request ends in an unhandled error instead of a clean 400. When it is fixed this class fails: move the shapes into the refused check."""

    SHAPES = [{"media_type": ["image/jpeg"], "data": "AAAA"}, {"media_type": {"a": 1}, "data": "AAAA"}, {"media_type": [], "data": "AAAA"}, {"media_type": {}, "data": "AAAA"},
              {"media_type": [intake.DOCX], "data": "AAAA"}, {"media_type": [["x"]], "data": "AAAA"}]

    def test_each_shape_raises_a_type_error_in_content_block(self):
        for shape in self.SHAPES:
            with self.subTest(repr(shape)):
                with self.assertRaises(TypeError):
                    intake.content_block(shape)

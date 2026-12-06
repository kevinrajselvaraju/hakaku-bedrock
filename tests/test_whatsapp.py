"""The WhatsApp summary is in the reply language and never carries a stray tag."""
import json
import unittest

from support import ask, model_answer

MALAY_SUMMARY = "HAK AKU: Gaji akhir anda mesti dibayar oleh majikan dan anda perlu simpan semua slip gaji untuk tuntutan."
ENGLISH_SUMMARY = "HAK AKU: Your employer must pay your final salary and you should keep all your payslips for the claim."


class TestWhatsapp(unittest.TestCase):
    def setUp(self):
        try:
            import app  # noqa: F401
        except ModuleNotFoundError:
            self.skipTest("boto3 not installed")

    def test_malay_summary_for_an_english_request_is_rebuilt(self):
        r = ask("I was fired and my employer has not paid me.", model_answer(whatsapp=MALAY_SUMMARY), exact_date="2026-11-16")
        wa = r["whatsapp"]
        self.assertTrue(wa.startswith("HAK AKU: Deadline:"), wa)
        self.assertIn("Next steps: 1) Write to your employer", wa)
        self.assertIn("Labour Department (JTK)", wa)
        self.assertNotIn("Gaji", wa)

    def test_english_summary_for_a_malay_request_is_rebuilt(self):
        r = ask("Saya dipecat dan majikan belum bayar gaji.", model_answer(whatsapp=ENGLISH_SUMMARY), language="ms", exact_date="2026-11-16")
        self.assertTrue(r["whatsapp"].startswith("HAK AKU: Tarikh akhir:"), r["whatsapp"])
        self.assertIn("Langkah seterusnya", r["whatsapp"])

    def test_a_summary_in_the_right_language_is_kept(self):
        r = ask("I was fired and my employer has not paid me.", model_answer(whatsapp=ENGLISH_SUMMARY), exact_date="2026-11-16")
        self.assertEqual(r["whatsapp"], ENGLISH_SUMMARY)

    def test_no_field_ever_contains_a_tag(self):
        bad = model_answer(whatsapp=ENGLISH_SUMMARY + "</whatsapp>", letter="Dear sir <letter>text</letter>",
                           triage="A <b>case</b>.", documents=["<doc>Payslips</doc>"])
        r = ask("I was fired and my employer has not paid me.", bad, exact_date="2026-11-16")
        text = json.dumps(r, ensure_ascii=False)
        for tag in ("</whatsapp>", "<letter>", "</letter>", "<b>", "<doc>"):
            self.assertNotIn(tag, text)
        self.assertIn("Payslips", text)
        self.assertIn("[OTHER PARTY]" if "[OTHER PARTY]" in text else "Dear sir", text)

    def test_placeholders_in_square_brackets_survive(self):
        r = ask("I was fired and my employer has not paid me.", model_answer(letter="Dear [OTHER PARTY], from [NAME]"), exact_date="2026-11-16")
        self.assertIn("[OTHER PARTY]", r["letter"])

    def test_schema_asks_for_the_reply_language(self):
        import app
        self.assertIn("reply language", app.SCHEMA["properties"]["whatsapp"]["description"])
        self.assertIn("whatsapp summary and the letter are written in English", app.system_prompt("en", __import__("datetime").date(2026, 12, 6), []))


if __name__ == "__main__":
    unittest.main()

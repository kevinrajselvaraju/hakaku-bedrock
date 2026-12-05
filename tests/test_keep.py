"""An answer is kept only on the device, only when asked, encrypted, for 30 minutes. Checked in the page source."""
import os
import unittest

with open(os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html"), encoding="utf-8") as _f:
    PAGE = _f.read()


class TestKeptAnswer(unittest.TestCase):
    def test_the_key_cannot_be_exported_and_nothing_uses_a_cookie(self):
        self.assertIn("generateKey({name:'AES-GCM',length:256},false,", PAGE)
        self.assertNotIn("document.cookie", PAGE)

    def test_it_expires_after_30_minutes(self):
        self.assertIn("KEEP_MS=30*60*1000", PAGE)
        self.assertIn("if(Date.now()<kept.until)return kept;", PAGE)

    def test_saving_happens_only_on_the_button(self):
        self.assertEqual(PAGE.count("s.put("), 1)
        self.assertIn("$('keep').onclick=function(){", PAGE)

    def test_every_language_has_the_words(self):
        for key in ("keep", "keepNote", "keepFail", "keptUntil", "keptShow", "keptErase"):
            self.assertEqual(PAGE.count("," + key + ":'") + PAGE.count("{" + key + ":'"), 4, key)


if __name__ == "__main__":
    unittest.main()

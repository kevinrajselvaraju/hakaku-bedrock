"""The PDF button prints the letter alone, also on phones that print the whole page."""
import os
import unittest

with open(os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html"), encoding="utf-8") as f:
    PAGE = f.read()


class TestPrintLetter(unittest.TestCase):
    def test_the_letter_is_printed_from_its_own_page_first(self):
        click = PAGE[PAGE.index("$('pdf').onclick"):PAGE.index("window.addEventListener('afterprint'")]
        self.assertLess(click.index("window.open('','_blank')"), click.index("createElement('iframe')"))
        self.assertLess(click.index("createElement('iframe')"), click.index("printViaClass(text,date,foot)}"))
        self.assertIn("w.print()", click)

    def test_the_letter_page_holds_only_the_letter_and_is_filled_as_text(self):
        page = PAGE[PAGE.index("function letterPage"):PAGE.index("function printViaClass")]
        self.assertIn("@page{size:A4;margin:18mm}", page)
        self.assertEqual(page.count("textContent="), 3)
        self.assertNotIn("innerHTML", page)

    def test_the_old_way_is_not_undone_before_a_phone_has_drawn_the_preview(self):
        self.assertIn("setTimeout(function(){document.body.classList.remove('print-letter')},1500)", PAGE)


if __name__ == "__main__":
    unittest.main()

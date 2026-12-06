"""New JavaScript stays small: the whole set the home page loads, compressed, under 30 KB."""
import gzip
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEW = ("nav.js", "theme.js", "intro.js", "tour.js", "how.js", "layout.js")


class TestBudget(unittest.TestCase):
    def test_new_scripts_compressed_size(self):
        total = 0
        for name in NEW:
            with open(os.path.join(ROOT, "frontend", name), "rb") as f:
                total += len(gzip.compress(f.read(), 9))
        self.assertLess(total, 30 * 1024, f"{total} bytes gzipped")

    def test_no_third_party_hosts_in_new_scripts(self):
        for name in NEW:
            with open(os.path.join(ROOT, "frontend", name), encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn("http://", text, name)
            self.assertNotIn("https://", text, name)


if __name__ == "__main__":
    unittest.main()

"""The SOS button builds the message on the device; check the links it makes."""
import os
import re
import shutil
import subprocess
import unittest

PAGE = os.path.join(os.path.dirname(__file__), "..", "frontend", "index.html")


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestSosLinks(unittest.TestCase):
    def test_location_is_added_only_when_known(self):
        with open(PAGE, encoding="utf-8") as f:
            line = re.search(r"^var sosLinks=.*$", f.read(), re.M).group(0)
        script = line + "\nvar a=sosLinks('help',{latitude:3.1,longitude:101.7}),b=sosLinks('help',null);" \
            "console.log([a.wa,a.mail,b.wa].join(' '))"
        out = subprocess.run(["node"], input=script, capture_output=True, encoding="utf-8", timeout=60, check=True)
        here, mail, none = out.stdout.split()
        self.assertIn("3.100000%2C101.700000", here)
        self.assertIn("3.100000%2C101.700000", mail)
        self.assertEqual(none, "https://wa.me/?text=help")


if __name__ == "__main__":
    unittest.main()

"""The README maps must keep building, or they rot."""
import os
import sys
import unittest
import xml.dom.minidom

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))
import features_map  # noqa: E402
import law_map  # noqa: E402


class TestMaps(unittest.TestCase):
    def test_law_map_is_valid_svg_with_every_verified_fact(self):
        import factsload
        svg = law_map.build()
        xml.dom.minidom.parseString(svg)
        self.assertGreaterEqual(svg.count('fill="#2EAD6B"'), len(factsload.load_index()))

    def test_features_map_is_valid_svg(self):
        xml.dom.minidom.parseString(features_map.build())

    def test_features_use_only_known_statuses(self):
        for items in features_map.FEATURES.values():
            for status, name in items:
                self.assertIn(status, ("live", "fakes", "todo"), name)


if __name__ == "__main__":
    unittest.main()

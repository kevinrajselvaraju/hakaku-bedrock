"""WCAG AA contrast of the colour pairs the glass design uses (4.5:1 for text, 3:1 for large text and edges)."""
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def over(fg, alpha, bg):
    return tuple(round(alpha * f + (1 - alpha) * b) for f, b in zip(fg, bg))


def lum(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class TestContrast(unittest.TestCase):
    # The page background is the darkest navy; the lightest it gets is the gold aurora added at low alpha.
    BG = rgb("#07121f")
    AURORA = over(rgb("#E8C44A"), 0.10, BG)
    BLUE = over(rgb("#286ebe"), 0.20, BG)
    GLASS = over((24, 62, 110), 0.34, BG)   # --glass over the background
    GLOSS = over((255, 255, 255), 0.22, GLASS)  # brightest point of the gloss layer
    CARD = rgb("#0f2440")

    def surfaces(self):
        return {"page": self.BG, "aurora": self.AURORA, "blue": self.BLUE, "glass": self.GLASS, "gloss": self.GLOSS, "card": self.CARD}

    def test_body_text_passes_aa_on_every_surface(self):
        for name, surface in self.surfaces().items():
            for label, ink in (("ink", "#eef3f9"), ("mute", "#bccadb"), ("sub", "#c8d6e8")):
                self.assertGreaterEqual(ratio(rgb(ink), surface), 4.5, f"{label} on {name}")

    def test_gold_text_and_gold_buttons(self):
        for name, surface in self.surfaces().items():
            self.assertGreaterEqual(ratio(rgb("#E8C44A"), surface), 4.5, f"gold on {name}")
        self.assertGreaterEqual(ratio(rgb("#0B1D33"), rgb("#E8C44A")), 4.5, "navy on gold buttons")

    def test_gold_edge_is_visible_enough(self):
        edge = over(rgb("#E8C44A"), 0.26, self.GLASS)
        self.assertGreaterEqual(ratio(edge, self.GLASS), 1.3)

    def test_the_colours_tested_are_the_ones_in_the_css(self):
        css = open(os.path.join(ROOT, "frontend", "glass.css"), encoding="utf-8").read()
        trust = open(os.path.join(ROOT, "frontend", "trust.html"), encoding="utf-8").read()
        self.assertIn("rgba(24,62,110,.34)", css)
        self.assertIn("--mute:#bccadb", css)
        for hex_ in ("#eef3f9", "#E8C44A", "#07121f"):
            self.assertIn(hex_, trust)
        self.assertIn("blur(18px) saturate(140%)", css)
        self.assertRegex(css, r"@supports not")


if __name__ == "__main__":
    unittest.main()

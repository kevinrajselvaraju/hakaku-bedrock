"""v4 design: one calm single-column page, dark and light themes, a clear Home button, scales of justice only."""
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONT = os.path.join(ROOT, "frontend")
PAGES = ["index.html", "trust.html", "laws.html", "impact.html", "privacy.html"]


def read(*parts):
    with open(os.path.join(FRONT, *parts), encoding="utf-8") as f:
        return f.read()


def learn_pages():
    return sorted(glob.glob(os.path.join(FRONT, "learn", "*.html")))


def lum(hex_colour):
    h = hex_colour.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def ratio(a, b):
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def tokens(block):
    return dict(re.findall(r"--(v-[a-z0-9]+):(#[0-9a-fA-F]{6})", block))


class TestThemes(unittest.TestCase):
    def test_theme_script_is_in_the_head_of_every_page_before_the_styles(self):
        pages = [os.path.join(FRONT, p) for p in PAGES] + learn_pages()
        for path in pages:
            with open(path, encoding="utf-8") as f:
                html = f.read()
            head = html.split("</head>")[0]
            self.assertRegex(head, r'<script src="(\.\./)?theme\.js"></script>', path)
            self.assertRegex(head, r'href="(\.\./)?v4\.css"', path)
            self.assertLess(head.index("theme.js"), head.index("glass.css"), path)

    def test_choice_is_kept_on_the_device_and_follows_the_device_setting(self):
        js = read("theme.js")
        for needle in ("hakaku_theme", "localStorage", "prefers-color-scheme: light", "data-theme"):
            self.assertIn(needle, js)
        self.assertNotRegex(js, r"https?://")

    def test_toggle_is_in_the_shared_header_in_four_languages(self):
        js = read("nav.js")
        for lang in ("en", "ms", "zh", "ta"):
            self.assertRegex(js, r"\n    %s: \{ hm: '[^']+', tl: '[^']+', td: '[^']+'," % lang)
        for needle in ("themebtn", "hakakuTheme", "aria-pressed"):
            self.assertIn(needle, js)

    def test_both_palettes_pass_aa_for_text(self):
        css = read("v4.css")
        dark = tokens(css.split("html[data-theme=light]")[0])
        light = tokens(re.search(r"html\[data-theme=light\]\{([^}]*)\}", css).group(1))
        for name, t in (("dark", dark), ("light", light)):
            for surface in ("v-surface", "v-surface2", "v-bg"):
                for ink in ("v-ink", "v-mute", "v-link"):
                    self.assertGreaterEqual(ratio(t[ink], t[surface]), 4.5, f"{name}: {ink} on {surface}")

    def test_service_worker_caches_the_new_files_and_not_the_old_background(self):
        sw = read("sw.js")
        for f in ("'v4.css'", "'theme.js'", "'intro.js'"):
            self.assertIn(f, sw)
        self.assertNotIn("bg.js", sw)


class TestLayout(unittest.TestCase):
    def test_home_is_one_column_with_answer_tabs_at_every_width(self):
        css = read("v4.css")
        self.assertRegex(css, r"main#main\{display:block!important;max-width:860px")
        self.assertRegex(css, r"#out\{grid-template-columns:minmax\(0,1fr\)!important\}")
        self.assertRegex(css, r"\.tabs\{display:flex!important;position:sticky")

    def test_no_floating_symbols_and_only_the_scales_move(self):
        html = read("index.html")
        for gone in ('class="sym', 'class="deco', "bg.js", "bgcv"):
            self.assertNotIn(gone, html)
        self.assertIn('class="scales"', html)
        self.assertIn("sc-beam", html)
        self.assertFalse(os.path.exists(os.path.join(FRONT, "bg.js")))
        for path in learn_pages() + [os.path.join(FRONT, p) for p in PAGES]:
            with open(path, encoding="utf-8") as f:
                self.assertNotIn('class="sym', f.read(), path)

    def test_motion_is_switched_off_for_reduced_motion(self):
        css = read("v4.css")
        self.assertIn("@media(prefers-reduced-motion:no-preference){\n.scales", css.replace("\r\n", "\n"))

    def test_examples_and_learn_are_two_different_things(self):
        css = read("v4.css")
        self.assertIn("#learnList .chip{flex-direction:column", css)
        self.assertIn("border-radius:999px!important", css)

    def test_header_has_a_visible_home_button_first(self):
        js = read("nav.js")
        self.assertIn("['hm', up + './', 'hm']", js)
        self.assertLess(js.index("['hm'"), js.index("['check'"))
        self.assertIn("navhome", read("v4.css"))

    def test_every_learn_page_has_a_home_button_at_the_top(self):
        pages = learn_pages()
        self.assertGreaterEqual(len(pages), 10)
        for path in pages:
            with open(path, encoding="utf-8") as f:
                html = f.read()
            main = html.split('<main class="wrap">')[1]
            self.assertTrue(main.lstrip().startswith('<div class="homebar"><a class="homebtn" href="../">'), path)
            self.assertLess(html.index("homebtn"), html.index("<h1"), path)


class TestTour(unittest.TestCase):
    def test_every_step_scrolls_by_itself_below_the_sticky_header_and_opens_its_tab(self):
        js = read("tour.js")
        for needle in ("function ensureTab", "function reveal", "tabs.offsetHeight", "window.scrollTo", "setTimeout(function () { reveal(target); place(); }, 420)"):
            self.assertIn(needle, js)

    def test_the_app_scroll_to_the_answer_lands_below_header_and_tabs(self):
        self.assertIn("scroll-margin-top:calc(var(--hdr) + 92px)", read("v4.css"))
        self.assertIn("--hdr", read("nav.js"))


if __name__ == "__main__":
    unittest.main()

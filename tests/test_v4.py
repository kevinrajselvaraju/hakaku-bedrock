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
        self.assertIn("'bg.js'", sw)


class TestLayout(unittest.TestCase):
    def test_home_is_one_column_with_answer_tabs_at_every_width(self):
        css = read("v4.css")
        self.assertRegex(css, r"main#main\{display:block!important;max-width:860px")
        self.assertRegex(css, r"#out\{grid-template-columns:minmax\(0,1fr\)!important\}")
        self.assertRegex(css, r"\.tabs\{display:flex!important;position:sticky")

    def test_no_floating_symbols_and_only_the_scales_move(self):
        html = read("index.html")
        for gone in ('class="deco',):
            self.assertNotIn(gone, html)
        self.assertNotIn('class="scales"', html)
        self.assertFalse(os.path.exists(os.path.join(FRONT, "scales.js")))
        self.assertNotIn("scales.js", read("nav.js"))
        self.assertNotIn("bgscale", read("v4.css"))
        for path in learn_pages() + [os.path.join(FRONT, p) for p in PAGES]:
            with open(path, encoding="utf-8") as f:
                self.assertNotIn('class="deco', f.read(), path)

    def test_motion_is_switched_off_for_reduced_motion(self):
        css = read("v4.css").replace("\r\n", "\n")
        self.assertIn("prefers-reduced-motion:no-preference", css)
        self.assertIn("scroll-behavior:smooth", css)

    def test_examples_and_learn_are_two_different_things(self):
        css = read("v4.css")
        self.assertNotIn("#learnList .chip{flex-direction:column", css)
        self.assertIn("html[data-theme=light] .chip{", css)

    def test_header_has_a_visible_home_button_first(self):
        js = read("nav.js")
        self.assertIn("['hm', up + './', 'hm']", js)
        self.assertLess(js.index("['hm'"), js.index("['laws'"))
        self.assertIn("navhome", read("v4.css"))

    def test_every_learn_page_has_a_breadcrumb_and_no_second_home_button(self):
        pages = learn_pages()
        self.assertGreaterEqual(len(pages), 10)
        for path in pages:
            with open(path, encoding="utf-8") as f:
                html = f.read()
            main = html.split('<main class="wrap">')[1]
            self.assertTrue(main.lstrip().startswith('<div class="homebar"><span class="crumb"><a href="../#learnT">'), path)
            self.assertNotIn("homebtn", html, path)


class TestSteadyLayout(unittest.TestCase):
    def test_nav_links_do_not_share_an_attribute_with_the_trust_numbers(self):
        # trust.html fills every [data-n] element with a number: the nav links must not use that name.
        self.assertNotIn("setAttribute('data-n',", read("nav.js"))
        self.assertIn("setAttribute('data-nav',", read("nav.js"))

    def test_header_and_footer_are_the_same_size_on_every_page(self):
        css = read("v4.css")
        self.assertIn("header{padding:0!important;height:76px", css)
        self.assertIn("footer .wrap{max-width:860px!important", css)
        self.assertIn("main.wrap{max-width:860px!important", css)
        js = read("nav.js")
        for needle in ("function footer()", "!brand.querySelector('small')"):
            self.assertIn(needle, js)

    def test_one_menu_breakpoint_for_every_language(self):
        css = read("v4.css").replace("\r\n", "\n")
        self.assertIn("@media(max-width:1279px){\n.menubtn{display:inline-flex}", css)
        self.assertIn("scrollbar-gutter:stable", css)

    def test_the_logo_is_the_same_in_both_themes(self):
        self.assertFalse(os.path.exists(os.path.join(FRONT, "assets", "logo-light.svg")))
        self.assertNotIn("logo-light", read("nav.js"))
        self.assertIn("html[data-theme=light] header .brand img{background:#0B1D33", read("v4.css"))
        self.assertNotIn("scales.js", read("sw.js"))

    def test_privacy_notice_opens_in_the_same_tab(self):
        self.assertNotRegex(read("index.html"), r'id="agreeLink"[^>]*target=')

    def test_examples_learn_tiles_and_answer_steps_show_the_way_forward(self):
        css = read("v4.css")
        for needle in ("counter-increment:st", "details>summary::after", ".tabs button::before{counter-increment:tabn", ".nextbtn"):
            self.assertIn(needle, css)
        js = read("layout.js")
        for needle in ("nextBtn", "backBtn", "back: 'Back'", "back: 'Kembali'", "next: 'Next'", "next: 'Seterusnya'"):
            self.assertIn(needle, js)

    def test_the_intro_is_the_gavel_then_the_logo(self):
        js = read("intro.js")
        for needle in ("in-gv", "in-lg", "assets/logo.svg"):
            self.assertIn(needle, js)

    def test_how_it_works_pieces_do_not_overlap(self):
        css = read("v4.css")
        self.assertIn(".hw-chip{position:static!important", css)


class TestBackground(unittest.TestCase):
    def test_dark_mode_keeps_the_original_blue_background_and_light_mode_is_plain(self):
        css = read("v4.css")
        self.assertNotIn(".bg::before,.sym,.orb", css)
        self.assertTrue(os.path.exists(os.path.join(FRONT, "bg.js")))
        self.assertIn("'bg.js'", read("sw.js"))
        self.assertIn('<script src="bg.js"></script>', read("index.html"))
        self.assertIn("html[data-theme=light] .orb{display:none!important}", css)
        self.assertIn(".sym,.deco,.side,.empty{display:none!important}", css)
        self.assertIn("@keyframes glit", css)
        self.assertIn("'gl'", read("bg.js"))
        self.assertIn("html[data-theme=light] .bg{background:radial-gradient(1100px 700px", css)
        self.assertIn("html[data-theme=light] .bg::before{opacity:.10!important", css)
        self.assertIn("radial-gradient(1000px 800px at 104% 12%", read("glass.css"))


class TestMotion(unittest.TestCase):
    def test_theme_switch_is_a_curtain_and_respects_reduced_motion(self):
        js = read("theme.js")
        for needle in ("startViewTransition", "theme-vt", "prefers-reduced-motion"):
            self.assertIn(needle, js)
        self.assertIn("@keyframes curtain", read("v4.css"))

    def test_page_changes_keep_the_header_and_background_in_place(self):
        css = read("v4.css")
        self.assertIn("@view-transition{navigation:none}", css)
        self.assertIn("html.theme-vt header,html.theme-vt .bg{view-transition-name:none}", css)


class TestAnswerActions(unittest.TestCase):
    def test_where_to_go_opens_its_tab_first(self):
        page = read("index.html")
        self.assertIn("hakakuSelectTab('where')", page)
        self.assertIn("window.hakakuSelectTab = select", read("layout.js"))

    def test_pdf_prints_the_letter_only(self):
        css = read("v4.css")
        self.assertIn("html body.print-letter>*:not(#printDoc){display:none!important}", css)

    def test_tabs_are_a_grid_that_never_crops(self):
        css = read("v4.css")
        self.assertIn(".tabs{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(118px,1fr))", css)

    def test_read_aloud_uses_a_local_female_voice_in_short_sentences(self):
        page = read("index.html")
        for needle in ("function bestVoice", "v.localService", "u.rate=0.97", "chunks.forEach"):
            self.assertIn(needle, page)



class TestTrustLanguages(unittest.TestCase):
    def test_trust_page_has_all_four_languages_and_a_four_way_switch(self):
        page = read("trust.html")
        for lang in ("en", "ms", "zh", "ta"):
            self.assertIn('data-page="%s"' % lang, page)
            self.assertIn('data-lang="%s"' % lang, page)
        nav = read("nav.js")
        self.assertIn("['zh', '中文']", nav)
        self.assertIn("['ta', 'தமிழ்']", nav)

    def test_every_language_block_has_the_same_sections_and_numbers(self):
        page = read("trust.html")
        blocks = re.findall(r'<div lang="(\w+)" data-page="\w+"[^>]*>(.*?)\s</div>\s*(?=<div lang|</main>)', page, re.S)
        self.assertEqual([b[0] for b in blocks], ["en", "ms", "zh", "ta"])
        for lang, body in blocks:
            self.assertEqual(body.count("<section>"), 5, lang)
            self.assertEqual(body.count("data-n="), 5, lang)


class TestBackButton(unittest.TestCase):
    def test_answer_steps_have_back_and_next_in_four_languages(self):
        js = read("layout.js")
        for needle in ("backBtn", "back: 'Back'", "back: 'Kembali'", "back: '上一步'", "back: 'பின்'"):
            self.assertIn(needle, js)
        css = read("v4.css")
        self.assertIn(".backbtn", css)
        self.assertIn(".nextrow [hidden]{display:none!important}", css)

class TestTour(unittest.TestCase):
    def test_every_step_scrolls_by_itself_below_the_sticky_header_and_opens_its_tab(self):
        js = read("tour.js")
        for needle in ("function ensureTab", "function reveal", "tabs.offsetHeight", "window.scrollTo", "setTimeout(function () { reveal(target); place(); }, 420)"):
            self.assertIn(needle, js)

    def test_the_app_scroll_to_the_answer_lands_below_header_and_tabs(self):
        self.assertIn("scroll-margin-top:calc(var(--hdr) + 20px)", read("v4.css"))
        self.assertIn("--hdr", read("nav.js"))


if __name__ == "__main__":
    unittest.main()


class TestInstantNavigation(unittest.TestCase):
    def test_changing_page_never_waits(self):
        css = read("v4.css")
        self.assertIn("@view-transition{navigation:none}", css)
        self.assertNotIn("setTimeout(function () { location.href", read("motion.js"))
        self.assertNotIn("leaving", read("motion.js"))

class TestLightTextColour(unittest.TestCase):
    def test_gold_text_is_blue_in_light_mode(self):
        css = read("v4.css")
        self.assertIn("html[data-theme=light] .src{color:#13406F!important", css)
        self.assertIn("html[data-theme=light] .step{color:#13406F!important}", css)
        self.assertIn("html[data-theme=light] .tag{background:#e3ecf8!important;color:#0B1D33!important}", css)

class TestSkipLink(unittest.TestCase):
    def test_skip_link_is_clipped_not_pushed_off_the_top(self):
        css = read("v4.css")
        self.assertIn(".skip{top:8px!important;clip-path:inset(50%)!important", css)
        self.assertIn(".skip:focus{clip-path:none!important", css)

class TestSelectedFilterCount(unittest.TestCase):
    def test_count_on_a_selected_filter_is_readable(self):
        self.assertIn("button[aria-pressed=true] small{color:inherit!important", read("v4.css"))

class TestLightDeadlineRing(unittest.TestCase):
    def test_deadline_ring_is_readable_in_light_mode(self):
        css = read("v4.css")
        for needle in ("html[data-theme=light] .ringtxt b{color:#0B1D33!important}", "html[data-theme=light] .ring .track{stroke:rgba(19,64,111,.14)!important}", "html[data-theme=light] .deadline.open .ring{color:#13663c!important}"):
            self.assertIn(needle, css)

class TestRememberLanguage(unittest.TestCase):
    def test_language_choice_is_kept_between_pages(self):
        js = read("nav.js")
        for needle in ("hakaku_lang", "localStorage.setItem(LANG_KEY, lang())", "function restoreLang()", "sel.dispatchEvent(new Event('change'"):
            self.assertIn(needle, js)

    def test_language_in_the_link_wins_and_only_the_choice_is_stored(self):
        js = read("nav.js")
        self.assertIn("new URLSearchParams(location.search).get('lang')", js)
        self.assertIn("var want = asked || savedLang();", js)
        self.assertNotIn("situation", js[js.index("LANG_KEY"):])


class TestDemoDatesReplay(unittest.TestCase):
    def test_sample_case_dates_move_to_today_but_law_dates_do_not(self):
        html = read("index.html")
        self.assertIn("render(replay(d),true)", html)
        body = html[html.index("function replay(d){"):html.index("function fallback(s){")]
        self.assertIn("['today','event_date','deadline','deadlines','letter','whatsapp']", body)
        for untouched in ("law_refs", "sources", "facts_checked"):
            self.assertNotIn(untouched, body)
        self.assertIn("var SHIFT_MON=", html)

"""Builds frontend/learn/<area>.html, sitemap.xml and robots.txt.

Legal text is copied word for word from the verified sections of backend/facts/*.md and offices from
backend/data/agencies.json. Nothing here may state law. Run after changing either:

    python tools/build_learn.py            write the pages
    python tools/build_learn.py --check    fail if the committed pages are out of date (CI)
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "backend"))

import factpick  # noqa: E402
import factsload  # noqa: E402

# deploy.ps1 and deploy.sh replace this with the stack's own address.
SITE = "https://d19uik703m3ers.cloudfront.net"

# area: (English name, Malay name, agencies in agencies.json, ids of facts that warn against a wrong assumption)
AREAS = {
    "work": ("Work", "Kerja", ("jtk", "jppm"), ("SBH-4", "SWK-6")),
    "gig": ("Gig work", "Kerja gig", ("jppm",), ("GIG-12",)),
    "renting": ("Renting", "Sewaan", (), ("SCL-2", "SCL-9")),
    "consumer": ("Consumer", "Pengguna", ("ttpm", "kpdn"), ("CON-4", "CON-10", "SCL-2")),
    "police": ("Police", "Polis", (), ()),
    "family": ("Family or domestic violence", "Keluarga atau keganasan rumah tangga", ("jkm",), ()),
    "housing": ("Buying a home", "Membeli rumah", ("ttpr",), ("HOU-6", "STR-6")),
    "land": ("Land", "Tanah", (), ("NLC-2", "NLC-10", "LAND-5")),
    "scam": ("Online scam or bank fraud", "Penipuan dalam talian atau bank", (), ("SCAM-10",)),
    "privacy": ("Personal data (PDPA)", "Data peribadi (PDPA)", ("pdpc",), ("PDPA-1",)),
    "harassment": ("Harassment and online harm", "Gangguan dan bahaya dalam talian", (), ()),
}
# The law files a learn page lists. Most pages use the files the answer prompt uses for that area; harassment lists
# only its own two Acts, not the whole Employment Act file the answer prompt also reads for it.
LEARN_FILES = {"harassment": ("sexual_harassment", "online_safety")}


def files_for(area):
    return LEARN_FILES.get(area) or factpick.AREA_FILES[area]

SONGKET = 'url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' width=\'56\' height=\'56\' viewBox=\'0 0 56 56\'%3E%3Cg fill=\'none\' stroke=\'%23E8C44A\' stroke-width=\'1.2\' stroke-linejoin=\'round\'%3E%3Cpath d=\'M0 56 28 0 56 56Z\'/%3E%3Cpath d=\'M14 56 28 28 42 56\'/%3E%3Cpath d=\'M28 56V28\'/%3E%3C/g%3E%3C/svg%3E")'

STYLE = """@font-face{font-family:Ubuntu;font-style:normal;font-weight:400;font-display:block;src:url(../assets/fonts/ubuntu-latin-400-normal.woff2) format("woff2")}
@font-face{font-family:Ubuntu;font-style:normal;font-weight:500 900;font-display:block;src:url(../assets/fonts/ubuntu-latin-700-normal.woff2) format("woff2")}
:root{color-scheme:dark;--navy:#0B1D33;--gold:#E8C44A;--bg:#07121f;--card:rgba(15,36,64,.58);--ink:#eef3f9;--mute:#a9b8ca;--line:rgba(232,196,74,.28);--accent:#E8C44A}
*{box-sizing:border-box}
body{margin:0;font-family:Ubuntu,system-ui,sans-serif;background:var(--bg);color:var(--ink);line-height:1.55;overflow-wrap:anywhere;position:relative}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.07;background:SONGKET 0 0/56px 56px}
header{background:var(--navy);color:#fff;padding:14px 0;border-bottom:3px solid var(--gold)}
.wrap{max-width:760px;margin:0 auto;padding:0 14px}
header .wrap{display:flex;align-items:center;justify-content:space-between;gap:10px}
.brand{display:flex;align-items:center;gap:10px;color:#fff;text-decoration:none;font-weight:700;font-size:1.25rem}
.brand img{width:34px;height:34px}
.toggle{display:flex;border:1px solid #ffffff55;border-radius:999px;overflow:hidden}
.toggle button{background:transparent;border:0;color:#fff;min-height:48px;min-width:52px;padding:7px 14px;font:inherit;font-weight:700;cursor:pointer}
.toggle button[aria-pressed=true]{background:var(--gold);color:var(--navy)}
h1{font-size:1.6rem;margin:22px 0 8px}
h2{font-size:1.1rem;margin:0 0 8px}
h3{font-size:.95rem;margin:14px 0 6px}
section{background:var(--card);-webkit-backdrop-filter:blur(12px) saturate(1.2);backdrop-filter:blur(12px) saturate(1.2);border:1px solid var(--line);border-radius:20px;padding:16px;margin-bottom:14px;box-shadow:0 8px 26px rgba(0,0,0,.24),inset 0 1px 0 rgba(255,255,255,.07)}
@media(prefers-reduced-transparency:reduce){section{-webkit-backdrop-filter:none;backdrop-filter:none;background:#0f2440}}
ul{margin:0;padding-left:20px}
li{margin-bottom:10px}
a{color:var(--accent)}
.cta{display:flex;align-items:center;justify-content:center;min-height:48px;margin:0 0 12px;padding:10px 16px;background:var(--gold);color:var(--navy);border-radius:12px;font-weight:700;text-decoration:none}
summary{min-height:48px;display:flex;align-items:center;cursor:pointer;font-weight:700}
.small{color:var(--mute);font-size:.85rem}
.src{display:block;font-size:.85rem}
footer{padding:4px 0 30px}
.side{display:none}
@media(min-width:1240px){
.side{display:block;position:fixed;top:110px;left:calc((100% - 760px)/2 - 232px);width:214px;max-height:calc(100vh - 140px);overflow:auto}
.side h2{font-size:.8rem;text-transform:uppercase;letter-spacing:.7px;color:var(--gold);margin:0 0 8px 6px}
.side a{display:flex;align-items:center;min-height:46px;margin-bottom:8px;padding:8px 14px;border:1px solid var(--line);border-radius:16px;background:var(--card);-webkit-backdrop-filter:blur(12px);backdrop-filter:blur(12px);color:var(--ink);text-decoration:none;font-size:.9rem;font-weight:700}
.side a:hover,.side a[aria-current=page]{border-color:var(--gold)}
.side a[aria-current=page]{background:var(--gold);color:var(--navy)}
}
[hidden]{display:none!important}""".replace("SONGKET", SONGKET)

SCRIPT = """function show(lang){
 document.documentElement.lang=lang;
 document.querySelectorAll('[data-t]').forEach(function(e){e.hidden=e.getAttribute('data-t')!==lang});
 document.querySelectorAll('[data-lang]').forEach(function(b){b.setAttribute('aria-pressed',String(b.getAttribute('data-lang')===lang))});
 document.querySelectorAll('[data-area]').forEach(function(a){a.href='../?area='+a.getAttribute('data-area')+(lang==='en'?'':'&lang='+lang)});
}
document.querySelectorAll('[data-lang]').forEach(function(b){b.onclick=function(){show(b.getAttribute('data-lang'))}});
var h=location.hash.replace('#','');
show(['ms','zh','ta'].indexOf(h)>-1?h:'en');"""

esc = html.escape


# Chinese and Tamil for the words around the facts (machine translated; the legal text itself stays in English and the
# official office names stay in Malay, as on the home page). Anything not listed here shows the Malay text.
ZT = {
    "Source": ("来源", "ஆதாரம்"),
    "checked": ("核对于", "சரிபார்க்கப்பட்டது"),
    "National": ("全国", "தேசிய அளவில்"),
    "File online": ("在线提交", "இணையத்தில் தாக்கல் செய்யுங்கள்"),
    "Learn your rights": ("了解您的权利", "உங்கள் உரிமைகளை அறிக"),
    "Home": ("首页", "முகப்பு"),
    "Work": ("工作", "வேலை"),
    "Gig work": ("零工", "கிக் வேலை"),
    "Renting": ("租房", "வாடகை"),
    "Consumer": ("消费者", "நுகர்வோர்"),
    "Police": ("警方", "காவல்துறை"),
    "Family or domestic violence": ("家庭或家庭暴力", "குடும்பம் அல்லது குடும்ப வன்முறை"),
    "Buying a home": ("购房", "வீடு வாங்குதல்"),
    "Land": ("土地", "நிலம்"),
    "Online scam or bank fraud": ("网络诈骗或银行欺诈", "இணைய மோசடி அல்லது வங்கி மோசடி"),
    "Personal data (PDPA)": ("个人资料（PDPA）", "தனிப்பட்ட தரவு (PDPA)"),
    "Harassment and online harm": ("骚扰与网络伤害", "துன்புறுத்தல் மற்றும் இணையத் தீங்கு"),
    "Each point below is copied from our verified notes, with its official source. This is legal information, not legal advice. No lawyer has reviewed it.": (
        "以下每一点均摘自我们已核实的笔记，并附官方来源。这是法律资讯，不是法律意见。没有律师审阅过。笔记仅有英文版。",
        "கீழே உள்ள ஒவ்வொரு குறிப்பும் அதிகாரப்பூர்வ ஆதாரத்துடன் எங்கள் சரிபார்க்கப்பட்ட குறிப்புகளிலிருந்து நகலெடுக்கப்பட்டது. இது சட்டத் தகவல், சட்ட ஆலோசனை அல்ல. எந்த வழக்கறிஞரும் இதைச் சரிபார்க்கவில்லை. குறிப்புகள் ஆங்கிலத்தில் மட்டுமே உள்ளன."),
    "Check my situation": ("查看我的情况", "என் நிலையைச் சரிபார்"),
    "Common mistakes to avoid": ("应避免的常见错误", "தவிர்க்க வேண்டிய பொதுவான தவறுகள்"),
    "What the verified facts say": ("已核实的事实", "சரிபார்க்கப்பட்ட உண்மைகள் கூறுவது"),
    "Where to go": ("该去哪里", "எங்கே செல்ல வேண்டும்"),
    "We have no verified office details for this topic yet. The sources below may say where to go.": (
        "我们暂时没有该主题已核实的办公室资料。下方来源可能说明该去哪里。",
        "இந்தத் தலைப்புக்கு சரிபார்க்கப்பட்ட அலுவலக விவரங்கள் இன்னும் இல்லை. எங்கே செல்ல வேண்டும் என்பதை கீழுள்ள ஆதாரங்கள் கூறலாம்."),
    "Official sources": ("官方来源", "அதிகாரப்பூர்வ ஆதாரங்கள்"),
}


def both(en, ms):
    zh, ta = ZT.get(en, (ms, ms))
    return (f'<span data-t="en">{esc(en)}</span><span data-t="ms" lang="ms" hidden>{esc(ms)}</span>'
            f'<span data-t="zh" lang="zh" hidden>{esc(zh)}</span><span data-t="ta" lang="ta" hidden>{esc(ta)}</span>')


def link(url, label):
    return f'<a href="{esc(url)}" target="_blank" rel="noopener">{label}</a>'


def headings(files):
    """{fact_id: the "## " heading it sits under}."""
    found = {}
    for name, text in factsload._verified_files(factsload.FACTS_DIR):
        if name[:-3] not in files:
            continue
        heading = ""
        for line in text.splitlines():
            if line.startswith("## "):
                heading = line[3:].strip()
            fact = re.match(r"- \[([A-Z]+-\d+)\]", line)
            if fact:
                found[fact.group(1)] = heading
    return found


def fact_item(fact_id, fact):
    if not fact["source_url"].startswith("https://") or not fact["verified_on"]:
        raise SystemExit(f"{fact_id} has no https source or verified date")
    return (f'<li data-fact="{fact_id}"><span lang="en">{esc(fact["text"])}</span><span class="src">'
            f'{link(fact["source_url"], both("Source", "Sumber") + ": " + esc(fact["act"]))} · '
            f'{both("checked", "disemak")} {fact["verified_on"]}</span></li>')


def office(o):
    parts = [f'<b>{esc(o["state"])}</b>' if o["state"] != "National" else both("National", "Seluruh negara"),
             both(o["name_en"], o["name_ms"]), f'<span lang="ms">{esc(o["address"])}</span>']
    if o["phone"]:
        parts.append(esc(o["phone"]))
    links = [link(o["source_url"], both("Source", "Sumber")) + f' · {both("checked", "disemak")} {o["verified_on"]}']
    if o["online_filing_url"]:
        links.insert(0, link(o["online_filing_url"], both("File online", "Failkan dalam talian")))
    parts.append(" · ".join(links))
    return "<li>" + "<br>".join(parts) + "</li>"


def page(area, index, titles, offices):
    name_en, name_ms, agencies, mistakes = AREAS[area]
    files = files_for(area)
    facts = {i: f for i, f in index.items() if f["file"][:-3] in files}
    under = headings(files)

    side = ('<nav class="side" aria-labelledby="sideT"><h2 id="sideT">' + both("Learn your rights", "Ketahui hak anda") + "</h2>"
            + "".join(f'<a href="{a}.html"' + (' aria-current="page"' if a == area else "") + ">" + both(v[0], v[1]) + "</a>"
                      for a, v in AREAS.items()) + "</nav>\n")
    out = [f"""<!DOCTYPE html>
<html lang="en">
<head>
<link rel="expect" href="#pageend" blocking="render">
<link rel="preload" href="../assets/fonts/ubuntu-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../assets/fonts/ubuntu-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HAK AKU – {esc(name_en)}: your rights</title>
<meta name="description" content="{esc(name_en)} rights in Malaysia: verified points with official sources, check dates and where to go. Legal information, not legal advice.">
<meta name="theme-color" content="#0B1D33">
<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="../assets/favicon-32.png" sizes="32x32" type="image/png">
<style>
{STYLE}
</style>
<script src="../theme.js"></script>
<link rel="stylesheet" href="../glass.css">
<link rel="stylesheet" href="../v4.css">
</head>
<body>
<div class="bg" aria-hidden="true"><i class="orb o1"></i><i class="orb o2"></i><i class="orb o3"></i><i class="sym s1"></i><i class="sym s2"></i><i class="sym s3"></i><i class="sym s4"></i><i class="sym s5"></i></div>
<header><div class="wrap">
  <a class="brand" href="../"><img src="../assets/logo.svg" alt="">HAK AKU</a>
  <div class="toggle"><button type="button" data-lang="en" aria-pressed="true">EN</button><button type="button" data-lang="ms" aria-pressed="false">BM</button><button type="button" data-lang="zh" aria-pressed="false">中文</button><button type="button" data-lang="ta" aria-pressed="false">தமிழ்</button></div>
</div></header>

{side}<main class="wrap">
<div class="homebar"><a class="homebtn" href="../"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M3 11.5 12 4l9 7.5M5.5 10v10h13V10M10 20v-5h4v5"/></svg>{both("Home", "Utama")}</a><span class="crumb">{both("Learn your rights", "Ketahui hak anda")} / {both(name_en, name_ms)}</span></div>
<h1>{both(name_en, name_ms)}</h1>
<p class="small">{both("Each point below is copied from our verified notes, with its official source. This is legal information, not legal advice. No lawyer has reviewed it.",
                       "Setiap perkara di bawah disalin daripada nota kami yang disahkan, bersama sumber rasminya. Ia maklumat undang-undang, bukan nasihat guaman. Tiada peguam menyemaknya. Nota tersebut dalam Bahasa Inggeris sahaja.")}</p>
<a class="cta" data-area="{area}" href="../?area={area}">{both("Check my situation", "Semak situasi saya")}</a>
"""]
    warn = [i for i in mistakes if i in facts]
    if len(warn) != len(mistakes):
        raise SystemExit(f"{area}: a listed warning fact is no longer verified: {set(mistakes) - set(warn)}")
    if warn:
        out.append(f'<section>\n<h2>{both("Common mistakes to avoid", "Kesilapan biasa yang perlu dielakkan")}</h2>\n<ul>\n'
                   + "\n".join(fact_item(i, facts[i]) for i in warn) + "\n</ul>\n</section>\n")

    out.append(f'<section>\n<h2>{both("What the verified facts say", "Apa yang fakta disahkan nyatakan")}</h2>\n')
    for stem in files:
        mine = [i for i, f in facts.items() if f["file"] == stem + ".md"]
        if not mine:
            continue
        groups = {}
        for i in mine:
            groups.setdefault(under.get(i, ""), []).append(i)
        out.append(f'<details>\n<summary lang="en">{esc(titles[stem])}</summary>\n')
        for heading, ids in groups.items():
            if heading:
                out.append(f'<h3 lang="en">{esc(heading)}</h3>\n')
            out.append("<ul>\n" + "\n".join(fact_item(i, facts[i]) for i in ids) + "\n</ul>\n")
        out.append("</details>\n")
    out.append("</section>\n")

    out.append(f'<section>\n<h2>{both("Where to go", "Ke mana perlu pergi")}</h2>\n')
    mine = [o for a in agencies for o in offices if o["agency"] == a]
    for agency in agencies:
        group = [o for o in mine if o["agency"] == agency]
        if group:
            out.append(f'<details>\n<summary>{both(group[0]["name_en"], group[0]["name_ms"])}</summary>\n<ul>\n'
                       + "\n".join(office(o) for o in group) + "\n</ul>\n</details>\n")
    if not mine:
        out.append(f'<p>{both("We have no verified office details for this topic yet. The sources below may say where to go.", "Belum ada butiran pejabat yang disahkan untuk topik ini. Sumber di bawah mungkin menyatakan ke mana perlu pergi.")}</p>\n')
    out.append("</section>\n")

    sources = {}
    for f in facts.values():
        act, dates = sources.setdefault(f["source_url"], (f["act"], set()))
        dates.add(f["verified_on"])
    out.append(f'<section>\n<h2>{both("Official sources", "Sumber rasmi")}</h2>\n<ul>\n' + "\n".join(
        f'<li>{link(url, esc(act))}<span class="src">{both("checked", "disemak")} {max(dates)}</span></li>'
        for url, (act, dates) in sources.items()) + "\n</ul>\n</section>\n")

    others = " · ".join(f'<a href="{a}.html">{both(v[0], v[1])}</a>' for a, v in AREAS.items() if a != area)
    out.append(f"""<p class="small">{others}</p>
</main>

<footer><div class="wrap"><a href="../">← HAK AKU</a></div></footer>

<script>
{SCRIPT}
</script>
<script src="../bg.js"></script>
<script src="../motion.js"></script>
<script src="../nav.js"></script>
<i id="pageend" hidden></i>
</body>
</html>
""")
    return "".join(out)


def build():
    """{path under frontend/: content}."""
    index, titles = factsload.load_index(), factsload.load_titles()
    with open(os.path.join(ROOT, "backend", "data", "agencies.json"), encoding="utf-8") as f:
        offices = json.load(f)
    files = {f"learn/{area}.html": page(area, index, titles, offices) for area in AREAS}
    urls = ["/"] + ["/" + path for path in files]
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    files["robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n"
    return files


def main(argv):
    stale = []
    for name, content in build().items():
        path = os.path.join(ROOT, "frontend", *name.split("/"))
        if "--check" in argv:
            try:
                with open(path, encoding="utf-8") as f:
                    current = f.read()
            except FileNotFoundError:
                current = None
            if current != content:
                stale.append(name)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(content)
    if stale:
        print("Out of date: " + ", ".join(stale) + "\nRun: python tools/build_learn.py")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

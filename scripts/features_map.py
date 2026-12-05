"""Draws docs/features-map.svg: every feature and how far it got. Statuses are kept by hand below.

Green = built, tested and working on the live site.
Gold  = built, but only tested in code or not yet tried by real users.
Red   = not built yet.
Regenerate with:  python scripts/features_map.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import treemap as T  # noqa: E402

L, F, N = "live", "fakes", "todo"
FEATURES = {
    "The answer": [
        (L, "Your rights in 30 seconds"), (L, "Triage: what kind of case"), (L, "Action plan"), (L, "Agency and how to file"),
        (L, "Documents to prepare"), (L, "Draft letter"), (L, "WhatsApp summary + share"), (L, "Cited sources per right"),
        (L, "Low-confidence flag"),
    ],
    "Deadlines (code, not AI)": [
        (L, "Unfair dismissal 60 days"), (L, "Police 24 hours"), (L, "Consumer 3 years"), (L, "Notice-period end date"),
        (L, "Wage claim rule (Sabah six years)"), (L, "Gig 60-day conciliation rule"), (L, "Scam: act now"), (L, "Land: claim period rule"),
        (L, "Privacy 21-day rule"),
    ],
    "Topics": [
        (L, "Work"), (L, "Gig work"), (L, "Renting"), (L, "Consumer"), (L, "Police"), (L, "Family violence"), (L, "Buying a home"),
        (L, "Land and native rights"), (L, "Online scams"), (L, "Personal data"), (L, "Not sure"), (L, "Moneylenders / Ah Long"),
        (L, "EPF and SOCSO"), (L, "Strata living"), (L, "Traffic summonses"),
    ],
    "Regions": [(L, "Peninsular Malaysia"), (L, "Labuan"), (L, "Sabah"), (F, "Sarawak (2025 gazette unread)"), (N, "Peninsular land code")],
    "Languages": [(L, "English"), (L, "Bahasa Malaysia"), (N, "Chinese"), (N, "Tamil")],
    "Safety and privacy": [
        (L, "Nothing you type is stored"), (L, "Anonymous feedback count"), (L, "Prompt-injection resistance"), (L, "Unknown topic: says so, refers to Legal Aid"),
        (L, "Unverified law never shown"), (L, "Input length cap"), (L, "API throttling"), (L, "Validated JSON answer"),
    ],
    "Platform on AWS": [
        (L, "Amazon Bedrock Claude Haiku 4.5"), (L, "Nova 2 Lite fallback"), (L, "Lambda + API Gateway"), (L, "CloudFront + private S3"),
        (L, "One-file SAM template"), (L, "Region ap-southeast-5 (Malaysia)"), (L, "Structured tool output"), (L, "CloudWatch logs, 14 days"),
    ],
    "Quality": [
        (L, "Unit tests on every PR"), (L, "Python lint on every PR"), (L, "HTML validity check"), (L, "Live 26-scenario check"),
        (L, "Source URL on every fact"), (L, "Citation test"), (N, "Load test"), (N, "Accessibility audit"),
    ],
    "App experience": [
        (L, "Mobile-first page"), (L, "Installable app (PWA)"), (F, "Offline page shell"), (L, "Share image for WhatsApp"),
        (L, "Deadline countdown card"), (N, "Voice input"), (N, "WhatsApp bot"), (N, "Lawyer / Legal Aid referral form"),
    ],
}


def build():
    total = {k: sum(1 for items in FEATURES.values() for s, _ in items if s == k) for k in (L, F, N)}
    body, height = T.draw_areas([(name, items) for name, items in FEATURES.items()], 1000)
    n = sum(total.values())
    legend = [(T.COLOURS[L], f"Built, tested, live: {total[L]}"), (T.COLOURS[F], f"Built, not fully proven: {total[F]}"),
              (T.COLOURS[N], f"Not built yet: {total[N]}")]
    title = f"{n} features in {len(FEATURES)} areas, and how far each one got"
    return T.svg_page(title, "Each bordered box is an area of the app. Each square is one feature..", legend, body, 1000, height)


if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "features-map.svg"), "w", encoding="utf-8") as f:
        f.write(build())
    print("wrote docs/features-map.svg")

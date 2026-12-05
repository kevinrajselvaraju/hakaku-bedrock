"""Deterministic deadline calculator for HAK AKU.

Deadlines are computed in plain code, never by the language model, so the
countdown the user sees is always arithmetic on a real calendar date.
Rules come from the verified facts file (facts_box.md).
"""
import datetime as dt

MYT = dt.timezone(dt.timedelta(hours=8))  # Malaysia has no daylight saving


def today_myt(now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    return now.astimezone(MYT).date()


def add_years(d, years):
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 Feb -> 28 Feb
        return d.replace(year=d.year + years, day=28)


TEXT = {
    "en": {
        "dismissal_rule": "Unfair dismissal: file a written representation with JPPM within 60 days of the dismissal date (Industrial Relations Act 1967 s.20).",
        "dismissal_notice_rule": "Unfair dismissal with notice: you may file during the notice period, but not later than 60 days after the notice ends (Industrial Relations Act 1967 s.20(1A)).",
        "dismissal_need_date": "Add the exact dismissal date to see your countdown. The limit is 60 days from that date.",
        "consumer_rule": "Consumer claim at the Tribunal for Consumer Claims (TTPM): claim within 3 years.",
        "police_rule": "Police can hold a person for up to 24 hours. After that a Magistrate must issue a remand order (CPC s.117). Act now.",
        "gig_rule": "Gig work: you can file a written complaint of dispute with the Conciliator (JPPM) within 60 days. For a deactivation, count from the date of the platform's written explanation of its decision. For other disputes, the 60 days run from the date the dispute arose, the date of the decision, or the 30th day after you lodged a complaint (Gig Workers (Conciliation Proceedings) Regulations 2026, reg. 2).",
        "dv_rule": "Domestic violence: you can ask the Social Welfare Department for an Emergency Protection Order at any time, with no police report needed. It is normally issued within about 2 hours and lasts 7 days (Domestic Violence Act 1994 s.3A). If you are in danger, call 999.",
        "homebuyer_rule": "Homebuyer claim at the Tribunal for Homebuyer Claims: file within 12 months. The 12 months run from the CCC date (late delivery), from the end of the defect liability period (defects), or from the date the sale agreement ended, depending on your claim.",
        "wage_rule": "Unpaid wages: the time limit depends on where you work. Sabah: no complaint after six years from when the claim arose (Labour Ordinance Sabah s.129B). Peninsular Malaysia and Sarawak: no wage-claim time limit is stated in our verified facts, so act early and keep your payslips.",
        "none": "No filing deadline is stated in our verified facts for this issue. Act early and keep your evidence.",
        "passed": "This deadline has passed. See Legal Aid (Jabatan Bantuan Guaman) immediately.",
        "today": "Today is the last day. Act now.",
        "left": "{n} day(s) left. Last day: {d}.",
        "last_day": "Last day",
    },
    "ms": {
        "dismissal_rule": "Pemecatan tidak adil: failkan representasi bertulis kepada JPPM dalam tempoh 60 hari dari tarikh pemecatan (Akta Perhubungan Perusahaan 1967 s.20).",
        "dismissal_notice_rule": "Pemecatan tidak adil dengan notis: anda boleh memfailkan semasa tempoh notis, tetapi tidak lewat daripada 60 hari selepas notis tamat (Akta Perhubungan Perusahaan 1967 s.20(1A)).",
        "dismissal_need_date": "Masukkan tarikh tepat pemecatan untuk melihat kiraan detik. Had masa ialah 60 hari dari tarikh itu.",
        "consumer_rule": "Tuntutan pengguna di Tribunal Tuntutan Pengguna Malaysia (TTPM): tuntut dalam tempoh 3 tahun.",
        "police_rule": "Polis boleh menahan seseorang sehingga 24 jam. Selepas itu Majistret mesti mengeluarkan perintah reman (KTJ s.117). Bertindak sekarang.",
        "gig_rule": "Kerja gig: anda boleh memfailkan aduan pertikaian bertulis kepada Pendamai (JPPM) dalam tempoh 60 hari. Bagi penyahaktifan, kira dari tarikh penjelasan bertulis platform tentang keputusannya. Bagi pertikaian lain, 60 hari dikira dari tarikh pertikaian berbangkit, tarikh keputusan, atau hari ke-30 selepas aduan dibuat (Peraturan-Peraturan Pekerja Gig (Prosiding Pendamaian) 2026, per. 2).",
        "dv_rule": "Keganasan rumah tangga: anda boleh memohon Perintah Perlindungan Kecemasan daripada Jabatan Kebajikan Masyarakat pada bila-bila masa, tanpa laporan polis. Ia biasanya dikeluarkan dalam masa kira-kira 2 jam dan sah selama 7 hari (Akta Keganasan Rumah Tangga 1994 s.3A). Jika anda dalam bahaya, hubungi 999.",
        "homebuyer_rule": "Tuntutan pembeli rumah di Tribunal Tuntutan Pembeli Rumah: failkan dalam tempoh 12 bulan. Tempoh 12 bulan dikira dari tarikh CCC (lewat penyerahan), dari akhir tempoh tanggungan kecacatan (kecacatan), atau dari tarikh perjanjian jual beli ditamatkan, bergantung pada tuntutan anda.",
        "wage_rule": "Gaji tertunggak: had masa bergantung pada tempat anda bekerja. Sabah: tiada aduan selepas enam tahun dari tarikh tuntutan timbul (Ordinan Buruh Sabah s.129B). Semenanjung Malaysia dan Sarawak: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda.",
        "none": "Tiada tarikh akhir pemfailan dinyatakan dalam fakta disahkan kami untuk isu ini. Bertindak awal dan simpan bukti.",
        "passed": "Tarikh akhir ini telah berlalu. Berjumpa Jabatan Bantuan Guaman dengan segera.",
        "today": "Hari ini hari terakhir. Bertindak sekarang.",
        "left": "{n} hari lagi. Hari terakhir: {d}.",
        "last_day": "Hari terakhir",
    },
}

MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt(d):
    return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"


def _dated(rule_key, event_date, today, days=None, years=None, lang="en"):
    t = TEXT[lang]
    last = event_date + dt.timedelta(days=days) if days is not None else add_years(event_date, years)
    left = (last - today).days
    if left < 0:
        status, headline = "passed", t["passed"]
    elif left == 0:
        status, headline = "today", t["today"]
    else:
        status, headline = "open", t["left"].format(n=left, d=fmt(last))
    return {
        "kind": "date", "status": status, "headline": headline, "rule": t[rule_key],
        "last_day": last.isoformat(), "last_day_label": fmt(last), "days_left": left,
        "event_date": event_date.isoformat(),
    }


def compute_deadline(issue_type, event_date, today, lang="en", notice_end=None):
    """Return a deadline dict. event_date and notice_end are datetime.date or None.

    notice_end only matters for unfair dismissal: if the worker was dismissed with
    notice, the 60 days run from the end of the notice period (IR Act s.20(1A)).
    """
    lang = lang if lang in TEXT else "en"
    t = TEXT[lang]
    if issue_type == "unfair_dismissal":
        if event_date is None:
            return {"kind": "need_date", "status": "unknown", "headline": t["dismissal_need_date"], "rule": t["dismissal_rule"]}
        if notice_end is not None and notice_end >= event_date:
            return _dated("dismissal_notice_rule", notice_end, today, days=60, lang=lang)
        return _dated("dismissal_rule", event_date, today, days=60, lang=lang)
    if issue_type == "consumer_claim":
        if event_date is None:
            return {"kind": "rule", "status": "unknown", "headline": t["consumer_rule"], "rule": t["consumer_rule"]}
        return _dated("consumer_rule", event_date, today, years=3, lang=lang)
    if issue_type == "arrest":
        return {"kind": "rule", "status": "urgent", "headline": t["police_rule"], "rule": t["police_rule"]}
    if issue_type == "domestic_violence":
        return {"kind": "rule", "status": "urgent", "headline": t["dv_rule"], "rule": t["dv_rule"]}
    if issue_type == "homebuyer_claim":
        return {"kind": "rule", "status": "info", "headline": t["homebuyer_rule"], "rule": t["homebuyer_rule"]}
    if issue_type == "wage_claim":
        return {"kind": "rule", "status": "info", "headline": t["wage_rule"], "rule": t["wage_rule"]}
    if issue_type in ("gig_deactivation", "gig_dispute"):
        return {"kind": "rule", "status": "info", "headline": t["gig_rule"], "rule": t["gig_rule"]}
    return {"kind": "none", "status": "info", "headline": t["none"], "rule": t["none"]}


def parse_date(value, today):
    """Parse YYYY-MM-DD. Reject future dates and dates older than 10 years."""
    if not value or not isinstance(value, str):
        return None
    try:
        d = dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None
    if d > today or d < today.replace(year=today.year - 10):
        return None
    return d


def parse_notice_end(value, today):
    """Parse YYYY-MM-DD for the end of a notice period. May be in the future (up to 1 year)."""
    if not value or not isinstance(value, str):
        return None
    try:
        d = dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None
    if d < today.replace(year=today.year - 10) or d > add_years(today, 1):
        return None
    return d

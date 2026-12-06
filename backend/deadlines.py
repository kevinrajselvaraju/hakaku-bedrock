"""Deterministic deadline calculator for HAK AKU.

Deadlines are computed in plain code, never by the language model, so the
countdown the user sees is always arithmetic on a real calendar date.
The rule text here states law: keep it consistent with backend/facts/ where a fact covers it..
"""
import datetime as dt
import re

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
        "wage_rule": "Unpaid wages: the time limit depends on where you work. Sabah: no complaint after six years from when the claim arose (Labour Ordinance Sabah s.129B). Peninsular Malaysia: no wage-claim time limit is stated in our verified facts, so act early and keep your payslips. Sarawak: no wage-claim time limit is stated in our verified facts, so act early and keep your payslips.",
        "wage_rule_sabah": "Sabah: no complaint after six years from when the claim arose (Labour Ordinance Sabah s.129B).",
        "wage_rule_peninsular": "Peninsular Malaysia: no wage-claim time limit is stated in our verified facts, so act early and keep your payslips.",
        "wage_rule_sarawak": "Sarawak: no wage-claim time limit is stated in our verified facts, so act early and keep your payslips.",
        "no_limit": "Our verified facts state no time limit for this.",
        "wage_short_sabah": "six years from when the claim arose (Sabah)",
        "wage_short_other": "no time limit stated in our verified facts",
        "land_rule": "Native customary rights: read the date in your official notice and act before it. Sarawak: send your compensation claim to the Superintendent within the period in the Minister's direction (not less than 60 days from publication), and you have 21 days from receiving the decision to ask for arbitration (Land Code s.5(3), s.5(4)). Sabah: the Collector's notice states the date by which you must make your claim (Land Ordinance s.13).",
        "scam_rule": "Scam: call your bank's 24-hour hotline and the National Scam Response Centre on 997 right now (997 calls must be made within 24 hours of the scam, 8am to 8pm daily), then make a police report. If the bank later refuses to help, you can go to FMOS within 6 months of the bank's final decision.",
        "privacy_rule": "Personal data: an organisation must answer your access or correction request within 21 days (it may take up to 14 more days only if it tells you in writing within the 21 days). No deadline for complaining to the Commissioner is stated in our verified facts, so act early.",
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
        "wage_rule": "Gaji tertunggak: had masa bergantung pada tempat anda bekerja. Sabah: tiada aduan selepas enam tahun dari tarikh tuntutan timbul (Ordinan Buruh Sabah s.129B). Semenanjung Malaysia: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda. Sarawak: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda.",
        "wage_rule_sabah": "Sabah: tiada aduan selepas enam tahun dari tarikh tuntutan timbul (Ordinan Buruh Sabah s.129B).",
        "wage_rule_peninsular": "Semenanjung Malaysia: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda.",
        "wage_rule_sarawak": "Sarawak: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda.",
        "no_limit": "Fakta disahkan kami tidak menyatakan had masa untuk ini.",
        "wage_short_sabah": "enam tahun dari tarikh tuntutan timbul (Sabah)",
        "wage_short_other": "tiada had masa dinyatakan dalam fakta disahkan kami",
        "land_rule": "Hak adat bumiputera: baca tarikh dalam notis rasmi anda dan bertindak sebelum tarikh itu. Sarawak: hantar tuntutan pampasan kepada Penguasa dalam tempoh dalam arahan Menteri (tidak kurang daripada 60 hari dari penerbitan), dan anda ada 21 hari dari menerima keputusan untuk meminta timbang tara (Kod Tanah s.5(3), s.5(4)). Sabah: notis Pemungut menyatakan tarikh anda mesti membuat tuntutan (Ordinan Tanah s.13).",
        "scam_rule": "Penipuan: hubungi talian hotline bank anda (24 jam) dan Pusat Respons Scam Kebangsaan di 997 sekarang (panggilan 997 mesti dibuat dalam 24 jam selepas penipuan, 8 pagi hingga 8 malam setiap hari), kemudian buat laporan polis. Jika bank kemudian enggan membantu, anda boleh ke FMOS dalam 6 bulan dari keputusan akhir bank.",
        "privacy_rule": "Data peribadi: organisasi mesti menjawab permintaan akses atau pembetulan anda dalam 21 hari (ia hanya boleh mengambil 14 hari lagi jika memberitahu anda secara bertulis dalam tempoh 21 hari). Tiada tarikh akhir mengadu kepada Pesuruhjaya dinyatakan dalam fakta disahkan kami, jadi bertindak awal.",
        "none": "Tiada tarikh akhir pemfailan dinyatakan dalam fakta disahkan kami untuk isu ini. Bertindak awal dan simpan bukti.",
        "passed": "Tarikh akhir ini telah berlalu. Berjumpa Jabatan Bantuan Guaman dengan segera.",
        "today": "Hari ini hari terakhir. Bertindak sekarang.",
        "left": "{n} hari lagi. Hari terakhir: {d}.",
        "last_day": "Hari terakhir",
    },
    # machine-translated, pending native review
    "zh": {
        "dismissal_rule": "不公平解雇：须在解雇日期起60天内向 JPPM（劳资关系局）提交书面申述（Industrial Relations Act 1967《1967年劳资关系法令》s.20）。",
        "dismissal_notice_rule": "附通知期的不公平解雇：您可在通知期内提交，但最迟不得超过通知期结束后60天（Industrial Relations Act 1967《1967年劳资关系法令》s.20(1A)）。",
        "dismissal_need_date": "请填写确切的解雇日期以查看倒计时。时限为该日期起60天。",
        "consumer_rule": "向 Tribunal for Consumer Claims（消费者索赔仲裁庭，TTPM）提出消费者索赔：须在3年内提出。",
        "police_rule": "警方最多可扣留一个人24小时。之后必须由推事发出延扣令（CPC《刑事程序法典》s.117）。请立即行动。",
        "gig_rule": "零工工作：您可在60天内向 Conciliator（调解员，JPPM 劳资关系局）提交书面争议投诉。若账号被停用，从平台对其决定作出书面解释之日起计算。其他争议的60天，从争议发生之日、决定作出之日或您提出投诉后第30天起计算（Gig Workers (Conciliation Proceedings) Regulations 2026《2026年零工工作者（调解程序）条例》reg. 2）。",
        "dv_rule": "家庭暴力：您可随时向 Social Welfare Department（社会福利局）申请紧急保护令，无需先向警方报案。通常约2小时内发出，有效期7天（Domestic Violence Act 1994《1994年家庭暴力法令》s.3A）。如有危险，请拨打999。",
        "homebuyer_rule": "向 Tribunal for Homebuyer Claims（购房者索赔仲裁庭）提出索赔：须在12个月内提交。视索赔类型，12个月从 CCC（完工合格证书）日期（延迟交房）、缺陷责任期结束日（房屋缺陷）或买卖合约终止日起计算。",
        "wage_rule": "拖欠工资：时限取决于您的工作地点。沙巴：索赔事由发生满六年后不得投诉（Labour Ordinance Sabah《沙巴劳工法令》s.129B）。西马：我们已核实的资料中没有列明工资索赔时限，请尽早行动并保留工资单。砂拉越：我们已核实的资料中没有列明工资索赔时限，请尽早行动并保留工资单。",
        "wage_rule_sabah": "沙巴：索赔事由发生满六年后不得投诉（Labour Ordinance Sabah《沙巴劳工法令》s.129B）。",
        "wage_rule_peninsular": "西马：我们已核实的资料中没有列明工资索赔时限，请尽早行动并保留工资单。",
        "wage_rule_sarawak": "砂拉越：我们已核实的资料中没有列明工资索赔时限，请尽早行动并保留工资单。",
        "no_limit": "我们已核实的资料中没有列明这方面的时限。",
        "wage_short_sabah": "索赔事由发生后六年（沙巴）",
        "wage_short_other": "我们已核实的资料中没有列明时限",
        "land_rule": "原住民习俗地权：请查看官方通知上的日期，并在该日期前行动。砂拉越：须在部长指示的期限内（自公布起不少于60天）向 Superintendent（土地测量局局长）提交赔偿申索，收到决定后有21天可要求仲裁（Land Code《土地法典》s.5(3)、s.5(4)）。沙巴：Collector（土地税收官）的通知会写明提出申索的截止日期（Land Ordinance《土地法令》s.13）。",
        "scam_rule": "诈骗：请立即致电银行的24小时热线及 National Scam Response Centre（全国诈骗应对中心）997（须在受骗后24小时内致电997，每日上午8时至晚上8时），然后向警方报案。若银行之后拒绝协助，您可在银行作出最终决定后6个月内向 FMOS（金融市场申诉服务机构）投诉。",
        "privacy_rule": "个人资料：机构必须在21天内答复您的查阅或更正请求（只有在这21天内书面通知您，才可再延长最多14天）。我们已核实的资料中没有列明向专员投诉的期限，请尽早行动。",
        "none": "我们已核实的资料中没有列明此事项的提交期限。请尽早行动并保留证据。",
        "passed": "此期限已过。请立即前往 Legal Aid（Jabatan Bantuan Guaman，法律援助局）。",
        "today": "今天是最后一天。请立即行动。",
        "left": "还剩{n}天。最后日期：{d}。",
        "last_day": "最后日期",
    },
    # machine-translated, pending native review
    "ta": {
        "dismissal_rule": "நியாயமற்ற பணிநீக்கம்: பணிநீக்கத் தேதியிலிருந்து 60 நாட்களுக்குள் JPPM (தொழில்துறை உறவுகள் துறை) இடம் எழுத்துப்பூர்வ முறையீடு செய்யுங்கள் (Industrial Relations Act 1967 (1967 தொழில்துறை உறவுகள் சட்டம்) s.20).",
        "dismissal_notice_rule": "அறிவிப்புக் காலத்துடன் நியாயமற்ற பணிநீக்கம்: அறிவிப்புக் காலத்திலேயே மனு செய்யலாம், ஆனால் அறிவிப்புக் காலம் முடிந்த 60 நாட்களுக்குப் பிறகு கூடாது (Industrial Relations Act 1967 (1967 தொழில்துறை உறவுகள் சட்டம்) s.20(1A)).",
        "dismissal_need_date": "காலக்கணக்கைக் காண சரியான பணிநீக்கத் தேதியைச் சேர்க்கவும். அந்தத் தேதியிலிருந்து 60 நாட்கள் வரம்பு.",
        "consumer_rule": "Tribunal for Consumer Claims (நுகர்வோர் கோரிக்கைத் தீர்ப்பாயம், TTPM) இல் நுகர்வோர் கோரிக்கை: 3 ஆண்டுகளுக்குள் கோருங்கள்.",
        "police_rule": "காவல்துறை ஒருவரை 24 மணிநேரம் வரை தடுத்து வைக்கலாம். அதன் பிறகு ஒரு மாஜிஸ்திரேட் காவல் நீட்டிப்பு உத்தரவு பிறப்பிக்க வேண்டும் (CPC (குற்றவியல் நடைமுறைச் சட்டத் தொகுப்பு) s.117). இப்போதே செயல்படுங்கள்.",
        "gig_rule": "கிக் வேலை: 60 நாட்களுக்குள் Conciliator (சமரச அதிகாரி, JPPM) இடம் எழுத்துப்பூர்வ தகராறு புகார் அளிக்கலாம். கணக்கு முடக்கத்திற்கு, தளம் தன் முடிவை எழுத்தில் விளக்கிய தேதியிலிருந்து கணக்கிடுங்கள். மற்ற தகராறுகளுக்கு, தகராறு எழுந்த தேதி, முடிவு எடுக்கப்பட்ட தேதி அல்லது நீங்கள் புகார் செய்த 30ஆம் நாளிலிருந்து 60 நாட்கள் ஓடும் (Gig Workers (Conciliation Proceedings) Regulations 2026 (2026 கிக் தொழிலாளர் (சமரச நடவடிக்கை) விதிமுறைகள்), reg. 2).",
        "dv_rule": "குடும்ப வன்முறை: காவல் புகார் இல்லாமலேயே எந்த நேரத்திலும் Social Welfare Department (சமூக நலத்துறை) இடம் அவசரப் பாதுகாப்பு உத்தரவு கேட்கலாம். இது பொதுவாக சுமார் 2 மணிநேரத்தில் வழங்கப்பட்டு 7 நாட்கள் செல்லுபடியாகும் (Domestic Violence Act 1994 (1994 குடும்ப வன்முறைச் சட்டம்) s.3A). ஆபத்தில் இருந்தால் 999 ஐ அழையுங்கள்.",
        "homebuyer_rule": "Tribunal for Homebuyer Claims (வீடு வாங்குவோர் கோரிக்கைத் தீர்ப்பாயம்) கோரிக்கை: 12 மாதங்களுக்குள் மனு செய்யுங்கள். உங்கள் கோரிக்கையைப் பொறுத்து, 12 மாதங்கள் CCC (நிறைவு மற்றும் இணக்கச் சான்றிதழ்) தேதியிலிருந்து (தாமத ஒப்படைப்பு), குறைபாட்டுப் பொறுப்புக் காலம் முடிவிலிருந்து (குறைபாடுகள்), அல்லது விற்பனை ஒப்பந்தம் முடிந்த தேதியிலிருந்து ஓடும்.",
        "wage_rule": "செலுத்தப்படாத ஊதியம்: கால வரம்பு நீங்கள் வேலை செய்யும் இடத்தைப் பொறுத்தது. சபா: கோரிக்கை எழுந்து ஆறு ஆண்டுகளுக்குப் பிறகு புகார் செய்ய முடியாது (Labour Ordinance Sabah (சபா தொழிலாளர் அவசரச் சட்டம்) s.129B). தீபகற்ப மலேசியா: ஊதியக் கோரிக்கைக்கான கால வரம்பு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை, எனவே விரைவாகச் செயல்பட்டு ஊதியச் சீட்டுகளை வைத்திருங்கள். சரவாக்: ஊதியக் கோரிக்கைக்கான கால வரம்பு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை, எனவே விரைவாகச் செயல்பட்டு ஊதியச் சீட்டுகளை வைத்திருங்கள்.",
        "wage_rule_sabah": "சபா: கோரிக்கை எழுந்து ஆறு ஆண்டுகளுக்குப் பிறகு புகார் செய்ய முடியாது (Labour Ordinance Sabah (சபா தொழிலாளர் அவசரச் சட்டம்) s.129B).",
        "wage_rule_peninsular": "தீபகற்ப மலேசியா: ஊதியக் கோரிக்கைக்கான கால வரம்பு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை, எனவே விரைவாகச் செயல்பட்டு ஊதியச் சீட்டுகளை வைத்திருங்கள்.",
        "wage_rule_sarawak": "சரவாக்: ஊதியக் கோரிக்கைக்கான கால வரம்பு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை, எனவே விரைவாகச் செயல்பட்டு ஊதியச் சீட்டுகளை வைத்திருங்கள்.",
        "no_limit": "எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இதற்கு கால வரம்பு குறிப்பிடப்படவில்லை.",
        "wage_short_sabah": "கோரிக்கை எழுந்ததிலிருந்து ஆறு ஆண்டுகள் (சபா)",
        "wage_short_other": "எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் கால வரம்பு குறிப்பிடப்படவில்லை",
        "land_rule": "பூர்வகுடி மரபுவழி நில உரிமை: அதிகாரப்பூர்வ அறிவிப்பில் உள்ள தேதியைப் படித்து அதற்கு முன் செயல்படுங்கள். சரவாக்: அமைச்சரின் உத்தரவில் உள்ள காலத்திற்குள் (வெளியீட்டிலிருந்து 60 நாட்களுக்குக் குறையாது) Superintendent (நில அளவைக் கண்காணிப்பாளர்) இடம் இழப்பீட்டுக் கோரிக்கையை அனுப்புங்கள்; முடிவைப் பெற்றதிலிருந்து நடுவர் தீர்ப்பைக் கேட்க 21 நாட்கள் உள்ளன (Land Code (நிலச் சட்டத் தொகுப்பு) s.5(3), s.5(4)). சபா: உங்கள் கோரிக்கையைச் செய்ய வேண்டிய தேதியை Collector (நில வருவாய் ஆட்சியர்) அறிவிப்பு குறிப்பிடும் (Land Ordinance (நில அவசரச் சட்டம்) s.13).",
        "scam_rule": "மோசடி: உங்கள் வங்கியின் 24 மணிநேர அவசர எண்ணையும் National Scam Response Centre (தேசிய மோசடி எதிர்ப்பு மையம்) 997 ஐயும் உடனே அழையுங்கள் (மோசடி நடந்த 24 மணிநேரத்திற்குள், தினமும் காலை 8 முதல் இரவு 8 வரை 997 ஐ அழைக்க வேண்டும்), பிறகு காவல் புகார் செய்யுங்கள். வங்கி பின்னர் உதவ மறுத்தால், வங்கியின் இறுதி முடிவிலிருந்து 6 மாதங்களுக்குள் FMOS (நிதிச் சந்தை குறைதீர்ப்புச் சேவை) ஐ அணுகலாம்.",
        "privacy_rule": "தனிப்பட்ட தரவு: உங்கள் அணுகல் அல்லது திருத்தக் கோரிக்கைக்கு ஒரு நிறுவனம் 21 நாட்களுக்குள் பதிலளிக்க வேண்டும் (அந்த 21 நாட்களுக்குள் எழுத்தில் தெரிவித்தால் மட்டுமே மேலும் 14 நாட்கள் வரை எடுக்கலாம்). ஆணையரிடம் புகார் செய்வதற்கான காலக்கெடு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை, எனவே விரைவாகச் செயல்படுங்கள்.",
        "none": "இந்தப் பிரச்சினைக்கான மனுக் காலக்கெடு எங்கள் சரிபார்க்கப்பட்ட தகவல்களில் இல்லை. விரைவாகச் செயல்பட்டு ஆதாரங்களை வைத்திருங்கள்.",
        "passed": "இந்தக் காலக்கெடு முடிந்துவிட்டது. உடனே Legal Aid (Jabatan Bantuan Guaman, சட்ட உதவித் துறை) ஐ அணுகுங்கள்.",
        "today": "இன்று கடைசி நாள். இப்போதே செயல்படுங்கள்.",
        "left": "{n} நாள்(கள்) உள்ளன. கடைசி நாள்: {d}.",
        "last_day": "கடைசி நாள்",
    },
}

MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONTHS_MS = ["Jan", "Feb", "Mac", "Apr", "Mei", "Jun", "Jul", "Ogo", "Sep", "Okt", "Nov", "Dis"]


def fmt(d, lang="en"):
    if lang == "zh":
        return f"{d.year}年{d.month}月{d.day}日"
    months = MONTHS_MS if lang == "ms" else MONTHS_EN
    return f"{d.day} {months[d.month - 1]} {d.year}"


ISO_DATE = re.compile(r"(?<![\d-])(\d{4})-(\d{2})-(\d{2})(?![\d-])")


def humanize(text, lang="en"):
    """Write every YYYY-MM-DD date in text the way people say it (16 Nov 2026; Malay month names in ms)."""
    def one(m):
        try:
            return fmt(dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3))), lang)
        except ValueError:
            return m.group(0)
    return ISO_DATE.sub(one, text) if isinstance(text, str) else text


def _dated(rule_key, event_date, today, days=None, years=None, lang="en"):
    t = TEXT[lang]
    last = event_date + dt.timedelta(days=days) if days is not None else add_years(event_date, years)
    left = (last - today).days
    if left < 0:
        status, headline = "passed", t["passed"]
    elif left == 0:
        status, headline = "today", t["today"]
    else:
        status, headline = "open", t["left"].format(n=left, d=fmt(last, lang))
    return {
        "kind": "date", "status": status, "headline": headline, "rule": t[rule_key],
        "last_day": last.isoformat(), "last_day_label": fmt(last, lang), "days_left": left,
        "event_date": event_date.isoformat(),
    }


def compute_deadline(issue_type, event_date, today, lang="en", notice_end=None, region=""):
    """Return a deadline dict. event_date and notice_end are datetime.date or None.

    notice_end only matters for unfair dismissal: if the worker was dismissed with
    notice, the 60 days run from the end of the notice period (IR Act s.20(1A)).
    region ("Sabah", "Sarawak", "Peninsular" or "") only matters for unpaid wages: a known region gets its own line.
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
    if issue_type == "land_ncr":
        return {"kind": "rule", "status": "info", "headline": t["land_rule"], "rule": t["land_rule"]}
    if issue_type == "scam":
        return {"kind": "rule", "status": "urgent", "headline": t["scam_rule"], "rule": t["scam_rule"]}
    if issue_type == "privacy_request":
        return {"kind": "rule", "status": "info", "headline": t["privacy_rule"], "rule": t["privacy_rule"]}
    if issue_type == "wage_claim":
        key = {"Sabah": "wage_rule_sabah", "Sarawak": "wage_rule_sarawak", "Peninsular": "wage_rule_peninsular"}.get(region, "wage_rule")
        short = t["wage_short_sabah"] if region == "Sabah" else t["wage_short_other"]
        return {"kind": "rule", "status": "info", "headline": t[key], "rule": t[key], "short": short}
    if issue_type in ("gig_deactivation", "gig_dispute"):
        return {"kind": "rule", "status": "info", "headline": t["gig_rule"], "rule": t["gig_rule"]}
    return {"kind": "none", "status": "info", "headline": t["none"], "rule": t["none"]}


def urgency(dl):
    """Sort key: the most urgent deadline first.

    Dated and still open (fewest days first), then urgent rules (police, violence, scams), then a passed
    date, then a date we still need, then plain information."""
    if dl.get("kind") == "date" and dl.get("status") in ("open", "today"):
        return (0, dl.get("days_left", 0))
    if dl.get("status") == "urgent":
        return (1, 0)
    if dl.get("kind") == "date":
        return (2, 0)
    if dl.get("kind") == "need_date":
        return (3, 0)
    return (4, 0)


def parse_date(value, today):
    """Parse YYYY-MM-DD. Reject future dates and dates older than 10 years."""
    if not value or not isinstance(value, str):
        return None
    try:
        d = dt.date.fromisoformat(value.strip()[:10])
    except ValueError:
        return None
    if d > today or d < add_years(today, -10):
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
    if d < add_years(today, -10) or d > add_years(today, 1):
        return None
    return d

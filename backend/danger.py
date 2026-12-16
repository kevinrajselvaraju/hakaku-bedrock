"""The web page's emergency word lists and notes, for replies that have no page (Telegram).

A copy of DG, AB, SC and the three notes in frontend/index.html: tests/test_danger_words.py fails if they differ.
"""
import re

PATTERNS = {
    'danger': '\\b(kill(ed|ing)? (me|us|myself|him|her|them|my)|murder|stab(bed|bing)?|strangl|chok(e|ed|ing) me|beat(s|ing)? (me|us|him|her|my)|beaten|punch(ed|es)? me|slap(ped|s)? me|hit(s|ting)? (me|my (wife|child|kids?|mother|father))|hurt(s|ing)? (me|my (wife|child|kids?))|abus(e|ed|es|ing|ive)|domestic violence|rape[ds]?|raping|molest|sexual(ly)? assault|grop(e|ed|ing)|indecent assault|kidnap|abduct|hostage|trafficked|locked (me|us) (in|up)|(will not|won.?t|not) let(ting)? me leave|stalk(s|ed|ing|er)|threaten(s|ed|ing)? (to |me|us|my)|has a (knife|gun|parang|weapon)|with a (knife|gun|parang)|suicid|kill myself|end my life|want to die|self.?harm|overdos|afraid for my life|not safe|unsafe at home|in danger|child(ren)? (is|are) (being )?(hurt|abused|beaten)|bleeding|unconscious|(was|got|been) killed|forc(ed|es) (himself|herself) on|touch(es|ed|ing)? (my|her|his) private|no point (in )?living|end(ing)? it all|(do not|don.?t) want to live|push(es|ed|ing)? me (down|(to|into|against) the (wall|floor|ground))|kil me|k[ .]i[ .]l[ .]l|(someone|stranger|a man) took my (daughter|son|child|baby)|follow(s|ed|ing)? me (home|every)|not breathing|stopped breathing|too many pills|hanged (himself|herself|in)|could hurt (her|him|them)|caned (my|him|her))\\w*\\b|tak (mahu|nak) hidup|tidak mahu hidup|terajang|lebam|不想活|打人|bunuh|tikam|tembak|cekik|dipukul|pukul (saya|kami|anak)|belasah|ditampar|didera|penderaan|dera (anak|isteri)|rogol|cabul|diliwat|culik|tebusan|diugut|ugut|ancam|parang|pisau|nak mati|mahu mati|mencederakan diri|tidak selamat|dalam bahaya|keganasan rumah tangga|ah long|along (datang|ugut)|杀|打我|殴打|被打|家暴|家庭暴力|虐待|强奸|强暴|性侵|猥亵|性骚扰|绑架|劫持|威胁|持刀|拿刀|有枪|自杀|想死|轻生|自残|生命危险|不安全|கொல்ல|கொலை|குத்த|சுட்ட|அடிக்க|அடித்த|துன்புறுத்த|பலாத்காரம்|வன்கொடுமை|கடத்த|மிரட்ட|கத்தி|துப்பாக்கி|தற்கொலை|சாக வேண்டும்|ஆபத்தில்|வன்முறை|nak bakar|akan bakar|bakar (kedai|rumah|kereta|motor)|(tak|tidak) (boleh|dibenarkan) keluar (dari )?(hostel|asrama|kilang|bilik)|dikurung|放火|高利贷|打老婆|打老公|打孩子',
    'welfare': '\\b(abus(e|ed|es|ing|ive)|domestic violence|child (abuse|neglect)|neglect(ed)? (child|children|my)|abandon(ed)? (baby|child)|sexual harassment|harassed sexually|(husband|wife|partner|father|mother) (hits|beats) me|locks? (her|his|the|my) (toddler|child|baby|kid)\\w* (alone|up)|abussing|ask(s|ed|ing)? (me )?for sex|(husband|wife|partner).{0,60}push(es|ed)? me)\\b|(suami|isteri|ayah|ibu) (saya )?pukul|打我|penderaan|didera|dera (anak|isteri)|keganasan rumah tangga|pengabaian|buang bayi|gangguan seksual|家暴|家庭暴力|虐待|遗弃|抛弃|性骚扰|துஷ்பிரயோகம்|குடும்ப வன்முறை|புறக்கணிப்பு|பாலியல் தொல்லை|tinggalkan dia sor?ang|dibiarkan sor?ang|குழந்தை.{0,30}அடிக்',
    'scam': '\\b(scam(s|med|mer|mers)?|fraud(ster)?|phishing|macau|love scam|investment scam|mule account|fake (police|bank|lhdn|mcmc|courier|bnm)|(otp|tac) (code|number)|apk file|(transferred|banked in) (the |my )?(money|funds|rm ?[\\d,]+)|gave (them |him |her )?(my )?(tac|otp)|(money|rm\\s?\\d+) (was )?(stolen|taken|gone|withdrawn)|hacked (bank|account)|(bank )?account (was |got |has been )?hacked|unauthori[sz]ed (transaction|transfer|withdrawal))\\b|penipu|penipuan|tertipu|ditipu|scammer|wang (saya )?(hilang|dicuri|dikeluarkan)|akaun (bank )?(digodam|dihack)|诈骗|被骗|骗子|骗钱|骗局|杀猪盘|钓鱼|转账给|被盗刷|账户被盗|மோசடி|ஏமாற்ற|ஏமாந்த|பணம் திருட|வங்கி கணக்கு.*(திருட|ஹேக்)|汇了.{0,20}给.{0,12}自称|自称.{0,8}(银行|警察|法院)',
}
NOTES = {
    'en': {
        'danger': 'If anyone is in danger right now, call 999 first. You can come back to this page afterwards.',
        'welfare': 'Abuse, domestic violence or neglect? Talian Kasih (15999) is a free, confidential 24-hour line run by the Social Welfare Department (JKM).',
        'scam': "Money already sent to a scammer? Call the National Scam Response Centre on 997 and your bank's hotline now, then make a police report. 997 is not a police report.",
    },
    'ms': {
        'danger': 'Jika sesiapa dalam bahaya sekarang, hubungi 999 dahulu. Anda boleh kembali ke halaman ini selepas itu.',
        'welfare': 'Penderaan, keganasan rumah tangga atau pengabaian? Talian Kasih (15999) ialah talian 24 jam yang percuma dan sulit di bawah Jabatan Kebajikan Masyarakat (JKM).',
        'scam': 'Wang sudah dihantar kepada penipu? Hubungi Pusat Respons Scam Kebangsaan di 997 dan talian hotline bank anda sekarang, kemudian buat laporan polis. 997 bukan laporan polis.',
    },
    'zh': {
        'danger': '如果现在有人处于危险中，请先拨打 999。之后您可以再回到本页。',
        'welfare': '遭受虐待、家庭暴力或被忽视？Talian Kasih（15999）是由社会福利局（JKM）运营的免费、保密的 24 小时热线。',
        'scam': '已把钱转给骗子？请立即致电全国诈骗应对中心 997 和您银行的热线，然后报警。997 不是警方报案。',
    },
    'ta': {
        'danger': 'இப்போது யாராவது ஆபத்தில் இருந்தால், முதலில் 999 ஐ அழைக்கவும். பிறகு இந்தப் பக்கத்திற்குத் திரும்பலாம்.',
        'welfare': 'துஷ்பிரயோகம், குடும்ப வன்முறை அல்லது புறக்கணிப்பா? Talian Kasih (15999) என்பது சமூக நலத் துறை (JKM) நடத்தும் இலவச, ரகசிய, 24 மணி நேர உதவி எண்.',
        'scam': 'பணத்தை மோசடிக்காரருக்கு அனுப்பிவிட்டீர்களா? தேசிய மோசடி பதிலளிப்பு மையத்தை 997 இல் உடனே அழைக்கவும், உங்கள் வங்கியின் ஹாட்லைனையும் அழைக்கவும்; பிறகு காவல் அறிக்கை செய்யவும். 997 காவல் அறிக்கை அல்ல.',
    },
}
# re.A: \b and \w mean the same here as in the page's JavaScript.
WORDS = {name: re.compile(pattern, re.I | re.A) for name, pattern in PATTERNS.items()}


def notes(text, lang):
    """The notes for every list the message matches, or "". The message is not kept."""
    return "".join(NOTES[lang][name] + "\n\n" for name, words in WORDS.items() if words.search(text))

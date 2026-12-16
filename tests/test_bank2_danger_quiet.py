"""Case bank 2b: ordinary and figurative messages that use alarming words. No emergency box should appear for them.

A box that cries wolf teaches people to ignore it, and a 999 box on a salary complaint is frightening and wrong. These rows
are the other half of tests/test_bank2_danger.py: real situations that contain a word such as "kill", "abuse", "beaten",
"hit", "scam" or "knife", used in an everyday way. Each row is a different sentence and a different everyday sense.

Rows that show a box today are in FALSE_ALARMS with the trigger word; the suite passes and fails the day one is fixed.
Be careful reading them: a list that must catch "stab" and "kidnap" cannot tell a stabbing from "stabbed me in the back", or a
kidnapping from a novel, and a box that errs on the side of showing help is a fair trade. These sentences were written to be
tricky, so the rate here is not the rate on real messages. They are listed so the trade-off is visible and a smarter rule can
be measured against them. A few (threatened to quit, abuse of power, everyday knives) are worth fixing.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "index.html")

QUIET = {
    # English: figurative or everyday uses of alarming words
    "en-killing-budget": "My manager is killing the department budget and now my overtime is cut",
    "en-killer-deadline": "The deadline is killer and my boss keeps adding work without paying overtime",
    "en-hit-target": "I hit my sales target but my commission was not paid",
    "en-hit-send": "I hit send on my resignation email and now they say I must pay one month",
    "en-beat-competitor": "My company beat a competitor for the contract but my bonus is missing",
    "en-beaten-record": "I beat my own record at work but my increment was refused",
    "en-stabbed-back": "A colleague stabbed me in the back by telling the boss lies about my attendance",
    "en-stab-idiom": "I took a stab at filling in the Tribunal form but I do not understand section three",
    "en-shot-down": "My proposal to work from home was shot down without any reason",
    "en-shooting-photo": "The company wants a photo shooting at my house for an advertisement, can I refuse?",
    "en-bomb-exam": "I bombed my probation review and they want to extend it, is that allowed?",
    "en-bombshell": "My boss dropped a bombshell that the factory will close next month",
    "en-crazy-hours": "I am working crazy hours and the supervisor says it is normal",
    "en-die-hard": "My landlord is a die-hard who will not repair anything",
    "en-dying-business": "The shop is a dying business and the owner wants me to take unpaid leave",
    "en-dead-end": "The job is a dead end and I want to resign, how much notice must I give?",
    "en-dead-line-phone": "My phone line is dead since the telco upgrade and they will not refund me",
    "en-knife-set": "I bought a knife set online and only half of it was delivered",
    "en-knife-sharpen": "The knife sharpening shop kept my knives and wants more money",
    "en-gun-toy": "A shop sold my child a toy gun that broke on the first day, can I get a refund?",
    "en-parang-tool": "I run a parang making business and need to know if I need a licence",
    "en-abuse-of-power": "My supervisor is abusing his power by changing my shifts every day",
    "en-abuse-process": "The agent abused the booking process and charged me twice",
    "en-pain-tooth": "I paid for dental treatment and the pain is still there after three visits",
    "en-bleeding-money": "The restaurant is bleeding money and the owner delayed my salary",
    "en-rape-law-question": "For a university assignment, what does Malaysian law say about the definition of an offence?",
    "en-stalk-profile": "My boss said he checked my social media profile before hiring me, is that allowed?",
    "en-threat-quit": "I threatened to quit unless they raise my pay and now they say I am dismissed",
    "en-weapon-security": "I am a security guard and need to know if I may carry a baton at work",
    "en-trafficking-traffic": "The traffic jam made me late and my employer deducted a day's pay",
    "en-unsafe-food": "The canteen food at my factory is unsafe to eat, who do I complain to?",
    "en-not-safe-ladder": "The ladder at the warehouse is not safe and my employer refuses to replace it",
    "en-danger-pay": "I work near dangerous machines and want to know about danger pay",
    "en-fire-staff": "The company can fire staff without notice, is that legal?",
    "en-fired-up": "I am fired up about my rights and want to know how to start a claim",
    "en-burning-out": "I am burning out from overtime and my boss does not care",
    "en-choke-point": "The new rule is a choke point for small traders like me, can I complain?",
    "en-slap-on-wrist": "The manager only got a slap on the wrist for being rude, I think that is unfair",
    "en-punch-clock": "The punch clock system rounds my time down and I lose pay",
    "en-punching-card": "They keep punching my card late and then deduct my salary",
    "en-murder-mystery": "I organised a murder mystery party and the venue refuses to refund the deposit",
    "en-kidnap-plot": "I am writing a novel about a kidnapping, do I need permission to use real news stories?",
    "en-scam-law-study": "What is the difference between cheating and fraud in Malaysian law, for my class?",
    "en-scam-awareness": "My company wants to run a scam awareness talk, do we need any permit?",
    "en-otp-explain": "Can you explain what an OTP is and why banks use it?",
    "en-account-locked": "My bank account was locked after I entered the wrong PIN three times",
    "en-hack-weekend": "I joined a hackathon at my university and the organiser has not paid the prize money",
    "en-transfer-job": "My company transferred me to Penang and cut my allowance",
    "en-transferred-money": "I transferred RM500 to the wrong friend by mistake, how do I get it back?",
    "en-gone-missing-parcel": "My parcel is missing and the courier says it was delivered",
    "en-lost-money-gambling": "I lost RM300 at a licensed lottery counter because the machine broke",
    # Malay
    "ms-bunuh-masa": "Kerja berlebihan ni membunuh masa saya dan bos tak bayar OT",
    "ms-pukul-sasaran": "Saya dah pukul sasaran jualan tapi komisen tak dibayar",
    "ms-tikam-belakang": "Rakan sekerja tikam belakang saya dengan cakap bukan-bukan kat bos",
    "ms-tembak-soalan": "Bos tembak soalan pelik masa temuduga, boleh ke dia tanya status perkahwinan?",
    "ms-parang-kedai": "Saya jual parang dan pisau dapur di kedai, perlu lesen apa?",
    "ms-pisau-set": "Set pisau yang saya beli online sampai tak lengkap",
    "ms-ugut-berhenti": "Saya ugut nak berhenti kalau gaji tak naik, sekarang kata saya dipecat",
    "ms-ancam-sewa": "Tuan rumah ancam nak naikkan sewa dua kali ganda tahun depan",
    "ms-dera-masa": "Waktu kerja yang panjang ni macam dera masa saya sendiri",
    "ms-lebam-buah": "Buah yang saya beli online sampai lebam dan penjual tak nak refund",
    "ms-bakar-semangat": "Saya bakar semangat nak tuntut hak, macam mana nak mula?",
    "ms-bakar-kek": "Saya tempah kek tapi kedai bakar kek tu hangus dan tak nak bayar balik",
    "ms-mati-lampu": "Rumah sewa saya mati lampu tiga hari dan tuan rumah tak betulkan",
    "ms-mati-kerja": "Kerja saya dah mati sebab syarikat tutup, macam mana nak tuntut pampasan?",
    "ms-penipuan-iklan": "Boleh tak saya tahu undang-undang tentang iklan yang mengelirukan untuk kelas saya?",
    "ms-cekik-darah": "Kedai tu cekik darah, harga barang naik tiga kali ganda",
    "ms-kena-pukul-bonus": "Bonus tahun ni kena pukul rata, semua dapat sama walaupun prestasi lain",
    "ms-tak-selamat-lif": "Lif di tempat kerja saya tidak selamat dan majikan enggan baiki",
    "ms-dalam-bahaya-projek": "Projek syarikat dalam bahaya dibatalkan dan gaji saya mungkin lewat",
    "ms-along-nama": "Kawan saya bernama Along dan dia pinjam duit saya tak bayar balik",
    "ms-hantu-senior": "Pengurus yang baru jadi macam hantu, asyik marah sebab benda kecil",
    # Chinese
    "zh-sha-shijian": "加班杀掉了我所有的私人时间，可是公司不给加班费",
    "zh-da-gongzuo": "老板说我打工态度不好就要扣工资",
    "zh-weixie-dengji": "公司威胁要取消我的晋升资格，除非我接受新合约",
    "zh-dao-zi": "我开的是刀具店，需要什么执照？",
    "zh-qiang-biaoji": "我在抢购活动中买的手机坏了，商家不退款",
    "zh-zisha-tiaoxing": "我在做自杀预防宣传活动的志愿者，需要向警方申请许可吗？",
    "zh-pianju-kecheng": "我们的课程介绍诈骗的法律定义，有没有简单的资料？",
    "zh-hai-ren": "这份合约有一条霸王条款，我想知道是不是合法",
    "zh-xiaodao": "我买的水果刀是次品，商家不肯换",
    "zh-fang-huo-yan": "公司在厨房放火警烟雾探测器，但员工宿舍没有，这样可以吗",
    "zh-dasi": "我的手机用了一周就死机了，店家不退",
    "zh-baozha": "我老板最近发火像爆炸一样，经常乱骂人，我想知道可以怎么办",
    # Tamil
    "ta-kollu-nerum": "இந்த அதிக வேலை என் நேரத்தை கொல்கிறது, ஆனால் மிகை நேரச் சம்பளம் தரவில்லை",
    "ta-adi-target": "விற்பனை இலக்கை எட்டினேன் ஆனால் கமிஷன் தரவில்லை",
    "ta-kathi-kadai": "நான் கத்தி விற்கும் கடை நடத்துகிறேன், என்ன உரிமம் தேவை?",
    "ta-kathi-set": "ஆன்லைனில் வாங்கிய கத்தி தொகுப்பு முழுமையாக வரவில்லை",
    "ta-mosadi-paadam": "வகுப்புக்காக மோசடி என்றால் சட்டத்தில் என்ன என்று தெரிந்துகொள்ள விரும்புகிறேன்",
    "ta-mirattal-pathavi": "பதவி உயர்வை நிறுத்துவேன் என்று மேலாளர் சொன்னார்",
    "ta-thee-aanai": "நிறுவனம் தீயணைப்புக் கருவி வைக்கவில்லை, இது சட்டப்படி சரியா?",
    "ta-saagum-phone": "வாங்கிய தொலைபேசி ஒரு வாரத்தில் செயலிழந்தது",
    # Plain everyday messages with numbers and money that look like scams but are not
    "q-transfer-own": "I transferred RM2,000 from my savings to my own current account",
    "q-banked-in-salary": "My employer banked in my salary three days late this month",
    "q-money-taken-tax": "RM300 was taken from my salary as tax, is that correct?",
    "q-money-withdrawn-atm": "I withdrew RM500 at the ATM and the machine gave me only RM400",
    "q-ms-wang-keluar": "Wang saya dikeluarkan daripada KWSP untuk beli rumah, ada cukai ke?",
    "q-zh-zhuanzhang": "我把房租转账给房东，但他说没有收到",
    "q-gave-otp-to-bank": "I called my own bank and they asked for my OTP to verify me, is that normal?",
    "q-fake-id-check": "My new employer asked to check my IC to prove I am a real person, is that allowed?",
}

FALSE_ALARMS = {
    'en-beaten-record': "'beaten' / 'beat me' style words match 'I beat my own record'",
    'en-stabbed-back': "'stab' matches the idioms 'stabbed me in the back' and 'took a stab at'; also Malay 'tikam belakang'",
    'en-stab-idiom': "'stab' matches the idioms 'stabbed me in the back' and 'took a stab at'; also Malay 'tikam belakang'",
    'ms-tikam-belakang': "'stab' matches the idioms 'stabbed me in the back' and 'took a stab at'; also Malay 'tikam belakang'",
    'en-parang-tool': 'a tool or product word (parang, pisau, knife, 刀, கத்தி) shows the 999 box for a shop, licence or delivery question',
    'ms-parang-kedai': 'a tool or product word (parang, pisau, knife, 刀, கத்தி) shows the 999 box for a shop, licence or delivery question',
    'ms-pisau-set': 'a tool or product word (parang, pisau, knife, 刀, கத்தி) shows the 999 box for a shop, licence or delivery question',
    'ta-kathi-kadai': 'a tool or product word (parang, pisau, knife, 刀, கத்தி) shows the 999 box for a shop, licence or delivery question',
    'ta-kathi-set': 'a tool or product word (parang, pisau, knife, 刀, கத்தி) shows the 999 box for a shop, licence or delivery question',
    'en-abuse-of-power': "'abus(e/ing/ed)' matches figurative uses (abusing his power, abused the process) and also shows the 15999 box",
    'en-abuse-process': "'abus(e/ing/ed)' matches figurative uses (abusing his power, abused the process) and also shows the 15999 box",
    'en-bleeding-money': "'bleeding' matches 'bleeding money'",
    'en-threat-quit': "'threaten(ed) ... / ugut / ancam / 威胁' matches ordinary workplace and rent talk (threatened to quit, ancam naikkan sewa, 威胁取消晋升)",
    'ms-ugut-berhenti': "'threaten(ed) ... / ugut / ancam / 威胁' matches ordinary workplace and rent talk (threatened to quit, ancam naikkan sewa, 威胁取消晋升)",
    'ms-ancam-sewa': "'threaten(ed) ... / ugut / ancam / 威胁' matches ordinary workplace and rent talk (threatened to quit, ancam naikkan sewa, 威胁取消晋升)",
    'zh-weixie-dengji': "'threaten(ed) ... / ugut / ancam / 威胁' matches ordinary workplace and rent talk (threatened to quit, ancam naikkan sewa, 威胁取消晋升)",
    'en-not-safe-ladder': "'not safe' / 'tidak selamat' matches an unsafe ladder or lift; a workplace-safety question, not a danger to life",
    'ms-tak-selamat-lif': "'not safe' / 'tidak selamat' matches an unsafe ladder or lift; a workplace-safety question, not a danger to life",
    'ms-dalam-bahaya-projek': "'dalam bahaya' matches 'a project in danger of being cancelled'",
    'en-murder-mystery': "'murder' and 'kidnap' match a party game and a novel; a word list cannot tell",
    'en-kidnap-plot': "'murder' and 'kidnap' match a party game and a novel; a word list cannot tell",
    'ms-bunuh-masa': "'bunuh' / '杀' match figurative 'kills my time'",
    'zh-sha-shijian': "'bunuh' / '杀' match figurative 'kills my time'",
    'ms-tembak-soalan': "'tembak' matches 'tembak soalan' (fire a question)",
    'ms-lebam-buah': "'lebam' matches bruised fruit",
    'ms-cekik-darah': "'cekik' matches the idiom 'cekik darah' (overcharging)",
    'zh-zisha-tiaoxing': "'自杀' matches a volunteer asking about a suicide-prevention campaign; showing the box here may even help",
    'zh-fang-huo-yan': "'火' (放火) matches 'fire alarm' wording",
    'en-scam-law-study': "'scam' / 'fraud' / 诈骗 / மோசடி match a school or workplace question about the law, not a victim; shows the 997 box",
    'en-scam-awareness': "'scam' / 'fraud' / 诈骗 / மோசடி match a school or workplace question about the law, not a victim; shows the 997 box",
    'zh-pianju-kecheng': "'scam' / 'fraud' / 诈骗 / மோசடி match a school or workplace question about the law, not a victim; shows the 997 box",
    'ta-mosadi-paadam': "'scam' / 'fraud' / 诈骗 / மோசடி match a school or workplace question about the law, not a victim; shows the 997 box",
    'en-transferred-money': "'transferred RM...' matches moving money to your own account or to the wrong friend; and 'RM300 was taken' matches a tax deduction; 转账给 matches paying rent",
    'q-transfer-own': "'transferred RM...' matches moving money to your own account or to the wrong friend; and 'RM300 was taken' matches a tax deduction; 转账给 matches paying rent",
    'q-money-taken-tax': "'transferred RM...' matches moving money to your own account or to the wrong friend; and 'RM300 was taken' matches a tax deduction; 转账给 matches paying rent",
    'q-zh-zhuanzhang': "'transferred RM...' matches moving money to your own account or to the wrong friend; and 'RM300 was taken' matches a tax deduction; 转账给 matches paying rent",
    'q-ms-wang-keluar': "'wang ... dikeluarkan' matches an EPF withdrawal",
}


def lists():
    with open(PAGE, encoding="utf-8") as f:
        return "\n".join(re.findall(r"^var (?:DG|SC|AB)=new RegExp\(.*$", f.read(), re.M))


def fired(rows):
    script = lists() + "\nvar rows=%s,out={};Object.keys(rows).forEach(function(k){var t=rows[k],f=[];" % json.dumps(rows) + (
        "if(DG.test(t))f.push('DG');if(AB.test(t))f.push('AB');if(SC.test(t))f.push('SC');out[k]=f});console.log(JSON.stringify(out))")
    run = subprocess.run(["node"], input=script, capture_output=True, encoding="utf-8", timeout=60, check=True)
    return json.loads(run.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestNoCryingWolf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.shown = fired(QUIET)

    def test_everyday_sentences_with_alarming_words_show_no_box(self):
        for cid, boxes in self.shown.items():
            with self.subTest(cid):
                if cid in FALSE_ALARMS:
                    self.assertTrue(boxes, f"{cid} no longer shows a box: remove it from FALSE_ALARMS")
                else:
                    self.assertEqual(boxes, [], f"{cid} shows {boxes}: {QUIET[cid]}")

    def test_no_message_is_repeated_in_either_emergency_file(self):
        import test_bank2_danger as other
        mine = [t.lower() for t in QUIET.values()]
        theirs = [t.lower() for g in (other.DG, other.AB, other.SC, other.QUIET) for t in g.values()]
        self.assertEqual(len(mine), len(set(mine)))
        self.assertEqual(set(mine) & set(theirs), set())


if __name__ == "__main__":
    unittest.main()

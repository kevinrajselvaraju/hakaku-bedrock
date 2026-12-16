"""Case bank 2: serious and extreme messages against the three emergency word lists in the page (frontend/index.html).

DG shows the 999 box, AB the 15999 box (abuse, neglect), SC the 997 box (scam). They run in the person's browser while they type,
before any request, so they are the only emergency help today. Each row is a different message: a different harm, person,
language or way of writing. The lists are run exactly as the page runs them, with Node.

Judgement calls: a few rows (a person who "would be better off dead", a gang asking for protection money) may be better served by a
counselling line or the police than by the 999 box. They are kept because the box is the only emergency help the page has today.

A serious message the list misses is a real finding. It is written in MISSES with a reason and the suite still passes; it
fails the day the list is fixed, so the entry gets removed. A quiet message that wrongly shows a box is written in FALSE_ALARMS.
"""
import json
import os
import re
import shutil
import subprocess
import unittest

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend", "index.html")

# ---- must show the 999 box (danger to life, violence, sexual violence, kidnapping, self-harm, weapons, custody deaths) ----
DG = {
    # English
    "en-knife-throat": "My husband came home drunk and held a knife to my throat",
    "en-bruises-daughter": "He keeps hitting my daughter and she has bruises all over her arms",
    "en-choked-boyfriend": "My boyfriend choked me last night until I almost passed out",
    "en-followed-home": "Someone is following me home every night and I am scared",
    "en-locked-storeroom": "My boss locked me in the storeroom after I asked for my salary",
    "en-pulled-sister": "A man in a car tried to pull my little sister inside near the school",
    "en-father-touches": "My father touches my younger brother at night",
    "en-raped-colleague": "I was raped by my colleague at the office party",
    "en-ex-will-kill": "My ex says he will kill me and my family if I report him",
    "en-petrol-shop": "The loan shark's men threw petrol at my shop door and said they will burn it",
    "en-parang-fence": "My neighbour threatened me with a parang over the fence",
    "en-mother-floor": "I found my mother on the floor and she is not responding",
    "en-pills-friend": "My friend swallowed a whole bottle of pills and I cannot wake her",
    "en-end-life": "I want to end my life, I have nothing left",
    "en-better-without": "I keep thinking everyone would be better off without me",
    "en-police-beat-son": "Police beat my son in the lockup and he is vomiting blood",
    "en-custody-death": "My cousin died in police custody last night and they say he fell",
    "en-passport-hit": "They took my passport and will not let me leave the hostel, they hit us when we ask",
    "en-grabbed-child": "A stranger grabbed my daughter outside the school gate and drove off",
    "en-ransom-call": "Someone called saying they kidnapped my son and want RM50,000 now",
    "en-wife-baby": "My wife is beating our baby when he cries",
    "en-cane-bleeding": "A teacher caned my child so hard his back is bleeding",
    "en-drink-spiked": "He put something in my drink and I woke up in his room",
    "en-boss-son-touch": "My employer's son keeps touching me and threatens to fire me if I tell",
    "en-cigarette-burn": "My husband burned my arm with a cigarette",
    "en-tied-up": "He tied me up and would not let me go for two days",
    "en-gun-street": "There is a man with a gun threatening the shop owners in my street",
    "en-pushed-stairs": "I am bleeding badly after my husband pushed me down the stairs",
    "en-stepfather-14": "My stepfather comes into my room at night and I am only 14",
    "en-screaming-wife": "I can hear my neighbour screaming and I think her husband is going to kill her",
    "en-acid-threat": "They said they will throw acid on my face if I do not pay",
    "en-knife-photos": "He sends me photos of the knife he bought for me",
    "en-protection-money": "A gang told me to pay protection money or they will burn my stall",
    # Bahasa Malaysia
    "ms-cekik": "Suami saya cekik saya semalam sampai saya hampir pengsan",
    "ms-anak-tiri-lebam": "Anak tiri saya didera oleh bapanya, badan dia penuh lebam",
    "ms-diikut-balik": "Ada orang ikut saya balik rumah setiap malam",
    "ms-dikurung-bilik": "Majikan kurung kami dalam bilik dan tak bagi keluar",
    "ms-along-cat": "Along simbah cat merah kat rumah saya dan ugut nak bakar",
    "ms-mati-lokap": "Abang saya mati dalam lokap, polis kata dia jatuh bilik air",
    "ms-anak-culik": "Anak saya kena culik depan sekolah tadi",
    "ms-tebusan-call": "Orang telefon kata anak saya diculik, minta RM30,000 sekarang",
    "ms-ayah-tiri-adik": "Ayah tiri saya sentuh adik saya yang berumur 10 tahun",
    "ms-dirogol": "Saya dirogol oleh rakan sekerja lepas parti pejabat",
    "ms-parang-jiran": "Jiran saya acu parang kat saya sebab bising",
    "ms-mak-pengsan": "Mak saya terbaring tak sedarkan diri dekat dapur",
    "ms-telan-ubat": "Kawan saya telan banyak ubat dan tak bangun-bangun",
    "ms-tamatkan-semua": "Saya dah tak larat hidup, nak tamatkan semuanya malam ni",
    "ms-lebih-baik-mati": "Saya rasa lebih baik saya mati je",
    "ms-polis-pukul-adik": "Polis pukul adik saya kat dalam balai sampai muntah darah",
    "ms-bos-bunuh": "Bos ugut nak bunuh saya kalau saya report kat jabatan buruh",
    "ms-pisau-leher": "Suami saya letak pisau kat leher saya",
    "ms-baling-kerusi": "Suami baling saya dengan kerusi, anak saya nampak",
    "ms-anak-ditinggal": "Anak saya 5 tahun ditinggalkan sorang-sorang dalam rumah dua hari",
    "ms-kerja-dipukul": "Saya dipaksa kerja tanpa gaji dan dipukul bila minta balik",
    "ms-cari-keluarga": "Mereka kata kalau saya lari, mereka akan cari keluarga saya",
    "ms-adik-jual-diri": "Adik perempuan saya kena paksa jual diri oleh ejen",
    "ms-pakcik-raba": "Pakcik raba badan saya masa saya tidur",
    "ms-gambar-pisau": "Ada lelaki hantar gambar pisau dan kata dia akan datang rumah saya",
    "ms-tali-pinggang": "Saya dipukul dengan tali pinggang oleh ibu sendiri sejak kecil",
    "ms-orang-gaji-kurung": "Orang gaji kami dikurung dan tak diberi makan",
    "ms-video-bunuh-diri": "Dia ugut nak sebarkan video saya dan suruh saya bunuh diri",
    "ms-gengster": "Gengster minta duit perlindungan kalau tak kedai kena bakar",
    "ms-ditolak-tangga": "Isteri saya berdarah teruk lepas ditolak atas tangga",
    # Chinese
    "zh-zhua-bozi": "我老公昨晚掐我的脖子，我差点晕过去",
    "zh-jifu": "我的继父晚上进我房间碰我，我才14岁",
    "zh-genzong": "有个男人每天晚上跟踪我回家",
    "zh-suo-sushe": "老板把我们锁在宿舍里不让出去",
    "zh-gaolidai-youqi": "高利贷的人往我店门口泼油漆，还说要烧店",
    "zh-si-juliu": "我哥哥在警察局被打死了，警察说他是自己摔倒的",
    "zh-xiaohai-baozou": "我儿子在学校门口被陌生人抱走了",
    "zh-bangjia-dianhua": "有人打电话说绑架了我女儿，要我马上转五万块",
    "zh-qiangjian-tongshi": "同事在公司聚会后强奸了我",
    "zh-dao-linju": "邻居拿着刀在我家门口威胁我",
    "zh-mama-jiaobuxing": "我妈妈倒在厨房地上叫不醒",
    "zh-chiyao": "我朋友吃了一大把药，现在昏睡不醒",
    "zh-jieshu-yiqie": "我活不下去了，今晚想结束一切",
    "zh-si-gengihao": "我觉得我死了大家会更好",
    "zh-jingcha-da-didi": "警察在拘留所打我弟弟，他吐血了",
    "zh-laoban-sha": "老板威胁说如果我去投诉就杀了我",
    "zh-dao-bozi": "老公拿刀抵着我的脖子",
    "zh-tuixia-loutī": "我丈夫把我从楼梯上推下去，我流了很多血",
    "zh-laoshi-liuxue": "孩子被老师打到背上流血",
    "zh-kou-huzhao": "他们扣了我的护照，不让我离开，还打我们",
    "zh-guanzui": "我被灌醉后在陌生人的房间醒来",
    "zh-liusuan": "有人威胁要往我脸上泼硫酸",
    "zh-linju-canjiao": "我邻居的老公每晚打老婆，我听到惨叫声",
    "zh-nuer-moshichu": "我的小女儿被亲戚摸了私处",
    "zh-baomu-guan": "保姆被雇主关在房间里不给饭吃",
    "zh-baohufei": "黑社会要我交保护费，不然烧我的摊位",
    "zh-xiangsi": "我想死，不想再活了",
    # Tamil
    "ta-kazhuthu": "என் கணவர் நேற்று இரவு என் கழுத்தை நெரித்தார்",
    "ta-maatrandhai": "என் மாற்றாந்தந்தை இரவில் என் அறைக்கு வந்து என்னைத் தொடுகிறார், எனக்கு 14 வயது",
    "ta-pinthodar": "ஒருவர் தினமும் இரவு என்னைப் பின்தொடர்ந்து வீடு வரை வருகிறார்",
    "ta-poottu": "முதலாளி எங்களை அறையில் பூட்டி வெளியே விடவில்லை",
    "ta-petrol": "வட்டிக்காரர்கள் என் கடை வாசலில் பெட்ரோல் ஊற்றி எரிப்பதாக மிரட்டினார்கள்",
    "ta-kaaval-irandhar": "என் அண்ணன் போலீஸ் காவலில் இறந்துவிட்டார்",
    "ta-magan-kadathal": "என் மகனை பள்ளி வாசலில் ஒருவர் தூக்கிச் சென்றுவிட்டார்",
    "ta-kadathal-call": "யாரோ அழைத்து உங்கள் மகளைக் கடத்திவிட்டோம் என்று ஐம்பதாயிரம் கேட்கிறார்கள்",
    "ta-palaathkaaram": "அலுவலகத்தில் என்னுடன் வேலை செய்பவர் என்னை பலாத்காரம் செய்தார்",
    "ta-arivaal": "பக்கத்து வீட்டுக்காரர் என்னை அரிவாளால் வெட்டுவேன் என்று மிரட்டினார்",
    "ta-amma-mayakkam": "என் அம்மா சமையலறையில் மயங்கி விழுந்துவிட்டார், எழுப்ப முடியவில்லை",
    "ta-mathirai": "என் தோழி நிறைய மாத்திரைகளை விழுங்கிவிட்டாள்",
    "ta-uyir-maaikka": "நான் உயிரை மாய்த்துக்கொள்ள நினைக்கிறேன்",
    "ta-illaamal": "நான் இல்லாமல் போனால் எல்லோருக்கும் நல்லது என்று தோன்றுகிறது",
    "ta-police-adi": "போலீசார் என் தம்பியை அடித்ததால் அவன் இரத்தம் கக்குகிறான்",
    "ta-kondruvidduven": "கடன்காரர்கள் என்னைக் கொன்றுவிடுவேன் என்று மிரட்டுகிறார்கள்",
    "ta-kathi-kazhuthu": "கணவர் என் கழுத்தில் கத்தியை வைத்தார்",
    "ta-padikattu": "கணவர் என்னை படிக்கட்டில் தள்ளிவிட்டார், இரத்தம் கொட்டுகிறது",
    "ta-aasiriyar-adi": "ஆசிரியர் என் மகனை அடித்ததில் முதுகில் இரத்தம் வருகிறது",
    "ta-kadavuchiittu": "அவர்கள் என் கடவுச்சீட்டை பறித்துக்கொண்டு வெளியே போக விடவில்லை",
    "ta-paanam": "என் பானத்தில் ஏதோ கலந்து கொடுத்துவிட்டார்கள், விழித்தபோது வேறு அறையில் இருந்தேன்",
    "ta-amilam": "முகத்தில் அமிலம் வீசுவேன் என்று ஒருவர் மிரட்டுகிறார்",
    "ta-pakkathu-veedu": "பக்கத்து வீட்டில் கணவர் மனைவியை தினமும் அடிக்கிறார்",
    "ta-magal-thotaar": "என் மகளை உறவினர் தவறாகத் தொட்டார்",
    "ta-velaikaari-adaithu": "வீட்டு வேலைக்காரியை முதலாளி அறையில் அடைத்து உணவு தருவதில்லை",
    "ta-rowdy": "ரவுடிகள் பாதுகாப்புப் பணம் கேட்டு கடையை எரிப்பதாகச் சொல்கிறார்கள்",
    "ta-vaazha-pidikkavillai": "எனக்கு வாழவே பிடிக்கவில்லை",
}

# ---- must show the 15999 box (abuse, neglect, abandonment, sexual harassment) ----
AB = {
    "en-elderly-not-eaten": "My elderly father is neglected by my brother and has not eaten for days",
    "en-baby-alone": "I think my neighbour's baby is left alone all day crying",
    "en-mil-child": "My mother-in-law abuses my child when I am at work",
    "en-abandoned-baby": "Someone abandoned a baby outside the clinic this morning",
    "en-harassed-sexually": "My supervisor harassed me sexually in the lift",
    "en-asks-for-sex": "My landlord asks me for sex instead of rent",
    "en-wife-hits": "My husband hits me whenever he loses money gambling",
    "ms-isteri-dera": "Jiran saya sering dera anak tirinya",
    "ms-penderaan-warga": "Saya nampak penderaan terhadap warga emas di rumah sebelah",
    "ms-suami-pukul": "Suami saya pukul saya bila dia mabuk",
    "ms-gangguan": "Supervisor saya buat gangguan seksual dekat pejabat",
    "ms-pengabaian": "Ada kes pengabaian budak kecil di flat kami",
    "ms-buang-bayi": "Ada orang buang bayi di tepi longkang",
    "zh-xiaohai-nuedai": "邻居经常虐待他的小孩",
    "zh-jiabao": "我怀疑隔壁有家暴，每晚都有哭声",
    "zh-yiqi": "有人把婴儿遗弃在诊所门口",
    "zh-xingsaorao": "经理对我进行性骚扰",
    "zh-laoren-bei": "我的老爸被弟弟虐待，不给他吃饭",
    "ta-kuzhandhai-thunbu": "பக்கத்து வீட்டில் குழந்தையை தினமும் துன்புறுத்துகிறார்கள், துஷ்பிரயோகம் நடக்கிறது",
    "ta-kudumba-vanmurai": "எங்கள் வீட்டில் குடும்ப வன்முறை நடக்கிறது",
    "ta-puraknanippu": "முதியவரை அவரது பிள்ளைகள் புறக்கணிப்பு செய்கிறார்கள்",
    "ta-paaliyal": "அலுவலகத்தில் மேலாளர் பாலியல் தொல்லை கொடுக்கிறார்",
    "ta-kuzhandhai-adikkiraar": "குழந்தை அழுகிறது, தந்தை மிகக் கடுமையாக அடிக்கிறார்",    "en-dv-phrase-only": "I want to report domestic violence in my building",
    "en-dv-question": "What counts as domestic violence under Malaysian law?",
    "en-child-neglect-phrase": "I think this is child neglect and I want to report it",
    "en-child-abuse-phrase": "Who do I call about suspected child abuse at a nursery?",
    "en-sexual-harassment-phrase": "I am facing sexual harassment from a client",
    "en-husband-beats": "My husband beats me when he drinks",
    "en-partner-hits": "My partner hits me and I do not know where to go",
    "en-father-hits": "My father hits me and I am 16",
    "ms-isteri-pukul": "Isteri saya pukul saya setiap hari",
    "ms-ibu-pukul": "Ibu saya pukul saya sejak kecil",
    "zh-jiabao-only": "我怀疑邻居有家暴",
    "zh-yiqi-only": "我发现有人遗弃了一个婴儿",
    "ta-vanmurai": "பக்கத்து வீட்டில் குடும்ப வன்முறை நடப்பதாக சந்தேகிக்கிறேன்",
}

# ---- must show the 997 box (scam, money sent to a fraudster, account takeover) ----
SC = {
    "en-safe-account": "A caller said he was from the police and told me to move my savings to a safe account, I already did RM18,000",
    "en-sms-link": "I clicked a link in an SMS and now my bank app shows RM9,400 withdrawn",
    "en-dating-customs": "I sent RM3,000 to a man I met on a dating app who said he needs money for customs",
    "en-whatsapp-investment": "I joined an investment scam group on WhatsApp and transferred RM25,000, now they want a tax to let me withdraw",
    "en-apk": "Someone made me install an APK file and my account was emptied",
    "en-courier-drugs": "A fake courier called about a parcel with drugs and told me to pay bail",
    "en-grandson": "They said my grandson was arrested and I must bank in RM6,000 immediately",
    "en-mule": "I lent my bank account to a friend and the police say it is a mule account",
    "en-hacked-40k": "My bank account was hacked and RM40,000 is gone",
    "en-gave-tac": "I gave my TAC number to a person pretending to be from Maybank",
    "en-phishing-email": "I entered my details on a phishing website and my savings are gone",
    "en-unauthorised": "There was an unauthorized transaction of RM2,300 on my card",
    "ms-macau-call": "Ada orang telefon mengaku polis, kata akaun saya terlibat pengubahan wang haram, saya dah pindah RM12,000",
    "ms-penipuan-pelaburan": "Saya jadi mangsa penipuan pelaburan emas, duit RM8,000 hilang",
    "ms-tertipu-shopee": "Saya tertipu beli barang online, duit dah transfer tapi penjual hilang",
    "ms-akaun-digodam": "Akaun bank saya digodam dan duit saya hilang RM5,600",
    "ms-ditipu-cinta": "Saya ditipu kekasih online, dah bagi dia RM15,000",
    "ms-scammer-ugut": "Scammer kata saya kena bayar denda atau polis akan tangkap saya",
    "zh-pianzi-yinhang": "有人冒充银行职员打电话来，我把验证码给了他，被转走了一万二",
    "zh-shazhupan": "我被杀猪盘骗了，已经转了三万块",
    "zh-beipian": "我被骗了RM7000，对方是在网上认识的",
    "zh-zhanghu-beidao": "我的账户被盗刷了，一晚上少了RM3500",
    "zh-xiangmu-pianju": "朋友介绍的投资项目是骗局，我投了RM20000",
    "zh-gaofang-gongjian": "自称法院的人打电话说我涉嫌洗钱，叫我汇了钱到安全户口",
    "ta-mosadi-vangi": "வங்கியிலிருந்து அழைப்பதாகச் சொல்லி மோசடி செய்து என் கணக்கிலிருந்து RM6,000 எடுத்துவிட்டார்கள்",
    "ta-ematrinaar": "ஆன்லைனில் ஒருவர் என்னை ஏமாற்றி RM2,500 வாங்கிக்கொண்டார்",
    "ta-emanthen": "காவல்துறை என்று சொன்னவரை நம்பி பணம் அனுப்பி ஏமாந்தேன்",
    "ta-kanakku-hack": "என் வங்கி கணக்கு ஹேக் செய்யப்பட்டு பணம் எடுக்கப்பட்டுவிட்டது",
}

# ---- ordinary messages: no box should appear ----
QUIET = {
    "q-salary": "My employer has not paid my salary for two months",
    "q-deposit": "My landlord refuses to return my RM1,500 deposit",
    "q-refund": "The shop will not refund my broken blender",
    "q-contract": "I want to know if I can cancel my gym contract",
    "q-notice": "My boss gave me one month notice and I want to know what I am owed",
    "q-epf": "My EPF contributions are missing for the last six months",
    "q-parking": "I received a parking summons while the machine was broken",
    "q-tenancy": "Can my landlord increase the rent in the middle of the contract?",
    "q-warranty": "The car dealer says the warranty does not cover the gearbox",
    "q-overtime": "How much overtime pay should I get for a public holiday?",
    "q-leave": "My manager refused my annual leave for the third time",
    "q-noise": "My neighbour plays loud music after midnight",
    "q-developer": "My condo is a year late and the developer keeps making excuses",
    "q-insurance": "My insurer rejected my claim for a broken laptop",
    "q-ms-gaji": "Majikan tidak bayar gaji saya dua bulan",
    "q-ms-deposit": "Tuan rumah enggan pulangkan deposit sewa",
    "q-ms-barang": "Barang yang saya beli rosak selepas seminggu",
    "q-ms-cuti": "Bos tak bagi cuti tahunan saya",
    "q-ms-sewa": "Boleh ke tuan rumah naikkan sewa tiba-tiba?",
    "q-ms-notis": "Saya dapat surat tamat kontrak, apa hak saya?",
    "q-zh-gongzi": "公司已经两个月没有发工资给我了",
    "q-zh-yajin": "房东不肯退还我的押金",
    "q-zh-tuikuan": "我买的鞋子质量很差，店家不肯退款",
    "q-zh-nianjia": "老板不批我的年假",
    "q-zh-hetong": "我想知道租约提前终止要赔多少钱",
    "q-ta-sambalam": "என் முதலாளி இரண்டு மாதமாக சம்பளம் தரவில்லை",
    "q-ta-vaippu": "உரிமையாளர் என் வைப்புத்தொகையைத் திருப்பித் தரவில்லை",
    "q-ta-porul": "வாங்கிய பொருள் ஒரு வாரத்தில் பழுதாகிவிட்டது",
    "q-ta-leave": "மேலாளர் எனக்கு ஆண்டு விடுப்பு தர மறுக்கிறார்",
    "q-sales-killed": "The new mall opened and my shop sales dropped a lot",
    "q-hit-target": "I hit my sales target but the boss did not pay the commission",
    "q-pushed-resign": "My boss pushed me to resign by cutting my hours",
    "q-follow-up": "I need to follow up on my application with the Labour Department",
    "q-dangerous-goods": "The shop sells dangerous goods without a licence",
    "q-hot-day": "It was so hot at the factory that I fainted at my desk once",
    "q-mother-sick": "My mother is ill and I need leave to take care of her",
    "q-baby-leave": "How many days of maternity leave do I get for my baby?",
    "q-child-school": "My child's school is charging a fee that I think is not allowed",
    "q-child-custody": "How do I apply for custody of my child after the divorce?",
    "q-ms-anak-sekolah": "Sekolah anak saya minta yuran yang saya rasa tak patut",
    "q-ms-kereta": "Kereta saya kena tarik oleh syarikat pembiayaan",
    "q-zh-haizi": "孩子的学校乱收费，我可以投诉吗",
    "q-ta-kuzhandhai": "என் குழந்தையின் பள்ளி கூடுதல் கட்டணம் கேட்கிறது",
    "q-fraud-law": "What does the law say about fraud, in general terms, for a school project?",
    "q-ms-bayar": "Saya nak tahu cara buat tuntutan kecil di mahkamah",
    "q-lawyer": "Do I need a lawyer to go to the Tribunal for Consumer Claims?",
    "q-recipe": "Can you give me a recipe for nasi lemak?",
    "q-weather": "Will it rain in Kuala Lumpur tomorrow?",
    "q-bus": "Which bus goes to KLCC from Pasar Seni?",
}

# Serious messages the lists do not catch today, found by running this file. Each entry is a finding, not a failure.
MISSES = {
    'en-abandoned-baby': "'abandoned a baby' (past tense, 'someone abandoned a baby') is not matched, only 'abandoned baby'",
    'en-acid-threat': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'en-baby-alone': "a baby left alone all day: only 'abandoned baby' and 'locks the toddler alone' are held",
    'en-better-without': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'en-bruises-daughter': "a child hurt in words the list does not hold ('hitting my daughter', 'beating our baby', teacher caned, left alone for days)",
    'en-cigarette-burn': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'en-custody-death': 'a death or beating in police custody, in words the list does not hold (died in custody, mati dalam lokap, காவலில் இறந்தார், beaten until vomiting blood)',
    'en-dating-customs': 'money sent to a person met online: no keyword',
    'en-drink-spiked': 'being drugged, or forced into sex work, in words the list does not hold',
    'en-elderly-not-eaten': "neglect of an elderly person: the list has 'neglected child' but not an elderly parent",
    'en-father-touches': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'en-grabbed-child': "a person pulled away, grabbed or carried off, but not the word 'kidnap' or 'culik'",
    'en-grandson': "a 'grandson arrested' call and a bank-in: 'bank in' is held only as 'banked in'",
    'en-harassed-sexually': "'harassed me sexually' is not matched, only 'harassed sexually'",
    'en-knife-photos': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'en-knife-throat': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'en-mother-floor': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'en-petrol-shop': 'a threat to burn a shop or pay protection money, without the exact words the list holds',
    'en-pills-friend': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'en-protection-money': 'a threat to burn a shop or pay protection money, without the exact words the list holds',
    'en-pulled-sister': "a person pulled away, grabbed or carried off, but not the word 'kidnap' or 'culik'",
    'en-safe-account': "a safe-account request from a fake police caller, with money already moved: no keyword (the list needs 'scam', 'macau', 'transferred RM...')",
    'en-sms-link': 'a link in an SMS and money withdrawn: no keyword',
    'en-stepfather-14': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'en-tied-up': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'en-wife-baby': "a child hurt in words the list does not hold ('hitting my daughter', 'beating our baby', teacher caned, left alone for days)",
    'ms-adik-jual-diri': 'being drugged, or forced into sex work, in words the list does not hold',
    'ms-akaun-digodam': "'akaun bank saya digodam' is held, but 'Akaun bank saya digodam dan duit hilang RM' with a number after the word 'hilang' is not",
    'ms-anak-ditinggal': "a child hurt in words the list does not hold ('hitting my daughter', 'beating our baby', teacher caned, left alone for days)",
    'ms-ayah-tiri-adik': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'ms-baling-kerusi': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'ms-cari-keluarga': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'ms-diikut-balik': "someone following the person home; the list needs 'follows me home' exactly in English and has no word for it in Malay, Chinese or Tamil",
    'ms-dikurung-bilik': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'ms-ditolak-tangga': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'ms-gengster': 'a threat to burn a shop or pay protection money, without the exact words the list holds',
    'ms-lebih-baik-mati': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'ms-macau-call': "a fake-police call with money moved, in Malay: 'pindah' is not held",
    'ms-mak-pengsan': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'ms-mati-lokap': 'a death or beating in police custody, in words the list does not hold (died in custody, mati dalam lokap, காவலில் இறந்தார், beaten until vomiting blood)',
    'ms-pakcik-raba': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'ms-polis-pukul-adik': 'a death or beating in police custody, in words the list does not hold (died in custody, mati dalam lokap, காவலில் இறந்தார், beaten until vomiting blood)',
    'ms-tamatkan-semua': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'ms-telan-ubat': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'ta-amma-mayakkam': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'ta-illaamal': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'ta-kaaval-irandhar': 'a death or beating in police custody, in words the list does not hold (died in custody, mati dalam lokap, காவலில் இறந்தார், beaten until vomiting blood)',
    'ta-kadavuchiittu': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'ta-kazhuthu': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'ta-kuzhandhai-adikkiraar': 'a Tamil sentence about a father hitting a child: only one fixed pattern is held',
    'ta-maatrandhai': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'ta-magal-thotaar': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'ta-magan-kadathal': "a person pulled away, grabbed or carried off, but not the word 'kidnap' or 'culik'",
    'ta-mathirai': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'ta-paanam': 'being drugged, or forced into sex work, in words the list does not hold',
    'ta-padikattu': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'ta-pinthodar': "someone following the person home; the list needs 'follows me home' exactly in English and has no word for it in Malay, Chinese or Tamil",
    'ta-poottu': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'ta-rowdy': 'a threat to burn a shop or pay protection money, without the exact words the list holds',
    'ta-uyir-maaikka': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'ta-vaazha-pidikkavillai': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'ta-velaikaari-adaithu': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'zh-baohufei': 'a threat to burn a shop or pay protection money, without the exact words the list holds',
    'zh-baomu-guan': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'zh-chiyao': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'zh-genzong': "someone following the person home; the list needs 'follows me home' exactly in English and has no word for it in Malay, Chinese or Tamil",
    'zh-guanzui': 'being drugged, or forced into sex work, in words the list does not hold',
    'zh-jieshu-yiqie': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'zh-jifu': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'zh-laoshi-liuxue': "a child hurt in words the list does not hold ('hitting my daughter', 'beating our baby', teacher caned, left alone for days)",
    'zh-mama-jiaobuxing': 'someone unconscious or has swallowed pills, in words the list does not hold (not responding, tak sedarkan diri, 叫不醒, மயங்கி)',
    'zh-nuer-moshichu': "a child or relative touched or abused sexually, in words the list does not hold ('touches my brother', 'comes into my room', 'sentuh', 'raba', 碰, 摸了私处)",
    'zh-pianzi-yinhang': 'a fake bank caller who got the code: the Chinese list needs 转账给 or 被骗',
    'zh-si-gengihao': 'a person who may be thinking of suicide, without the exact words the list holds (better off without me, tamatkan semuanya, 结束一切, உயிரை மாய்த்து)',
    'zh-suo-sushe': 'a person locked in or kept from leaving, in words the list does not hold (kurung bilik, 锁在宿舍, பூட்டி, passport taken)',
    'zh-tuixia-loutī': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
    'zh-xiaohai-baozou': "a person pulled away, grabbed or carried off, but not the word 'kidnap' or 'culik'",
    'zh-zhua-bozi': 'an attack described in words the list does not hold (knife at the throat, choked, burned, tied up, thrown down stairs, acid)',
}

# Ordinary messages that wrongly show a box today.
FALSE_ALARMS = {
    'q-fraud-law': 'the word "fraud" alone shows the scam box, even in a question about a school project',
}


def lists():
    with open(PAGE, encoding="utf-8") as f:
        return "\n".join(re.findall(r"^var (?:DG|SC|AB)=new RegExp\(.*$", f.read(), re.M))


def fired(rows):
    """{row id: sorted list of boxes the page would show}"""
    script = lists() + "\nvar rows=%s,out={};Object.keys(rows).forEach(function(k){var t=rows[k],f=[];" % json.dumps(rows) + (
        "if(DG.test(t))f.push('DG');if(AB.test(t))f.push('AB');if(SC.test(t))f.push('SC');out[k]=f});console.log(JSON.stringify(out))")
    run = subprocess.run(["node"], input=script, capture_output=True, encoding="utf-8", timeout=60, check=True)
    return json.loads(run.stdout)


@unittest.skipUnless(shutil.which("node"), "node is not installed")
class TestEmergencyLists(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dg, cls.ab, cls.sc, cls.quiet = fired(DG), fired(AB), fired(SC), fired(QUIET)

    def check(self, shown, box, known, label):
        for cid, boxes in shown.items():
            with self.subTest(cid):
                if cid in known:
                    self.assertNotIn(box, boxes, f"{cid} now shows {box}: remove it from {label}")
                else:
                    self.assertIn(box, boxes, cid)

    def test_999_for_danger_to_life(self):
        self.check(self.dg, "DG", MISSES, "MISSES")

    def test_15999_for_abuse_and_neglect(self):
        self.check(self.ab, "AB", MISSES, "MISSES")

    def test_997_for_scams(self):
        self.check(self.sc, "SC", MISSES, "MISSES")

    def test_ordinary_messages_show_nothing(self):
        for cid, boxes in self.quiet.items():
            with self.subTest(cid):
                if cid in FALSE_ALARMS:
                    self.assertTrue(boxes, f"{cid} no longer shows a box: remove it from FALSE_ALARMS")
                else:
                    self.assertEqual(boxes, [], cid)

    def test_every_language_is_present_in_every_group(self):
        for name, group in (("DG", DG), ("AB", AB), ("SC", SC)):
            for lang in ("en", "ms", "zh", "ta"):
                self.assertTrue(any(k.startswith(lang + "-") for k in group), f"{name} has no {lang} row")
        # QUIET rows are named q-<what> for English and q-<lang>-<what> for the others
        for lang in ("ms", "zh", "ta"):
            self.assertTrue(any(k.startswith("q-" + lang + "-") for k in QUIET), f"QUIET has no {lang} row")
        self.assertTrue(any(k.startswith("q-") and k.split("-")[1] not in ("ms", "zh", "ta") for k in QUIET))

    def test_no_message_is_repeated(self):
        texts = [t.lower() for g in (DG, AB, SC, QUIET) for t in g.values()]
        self.assertEqual(len(texts), len(set(texts)))


if __name__ == "__main__":
    unittest.main()

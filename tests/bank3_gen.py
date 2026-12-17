"""Seeded generators for the third case bank (tests/test_bank3_*.py). Not a test file.

Every generator is deterministic (a fixed seed), returns rows that are all different, and states what the correct result is by
construction, for example "this secret was planted, so it must not come out", or from plain calendar arithmetic. None of it asserts
what any law says.
"""
import random

LANGS = ("en", "ms", "zh", "ta")


def rng(name):
    return random.Random("hakaku-bank3-" + name)


def unique(rows, key=lambda r: r[1]):
    """Keep the first row for each distinct input text, so no case repeats another."""
    seen, out = set(), []
    for r in rows:
        k = key(r)
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def digits(r, n):
    first = str(r.randint(1, 9))
    return first + "".join(str(r.randint(0, 9)) for _ in range(n - 1))


# ---------------------------------------------------------------- sentences that carry a planted detail
# {S} is where the planted detail goes. Every sentence is a different small situation.
CONTEXT = {
    "en": [
        "I was told to send {S} to my supervisor before Friday",
        "The clerk at the counter asked me to write {S} on the form",
        "My landlord wants {S} for the tenancy file and I am not sure why",
        "{S} is what the agent put on my contract",
        "They copied {S} and kept it in a drawer",
        "Please note {S} when you reply to my complaint",
        "After the interview HR emailed me and asked for {S}",
        "The shop assistant read out {S} loudly in front of everyone",
        "I found {S} printed on a letter that was not meant for me",
        "My cousin gave {S} to the workshop owner and now they will not return the car",
        "Dear Sir, my details are {S}. I have not been paid for two months.",
        "Notes from the call: customer says {S}; refund still pending",
        "The delivery rider texted {S} and then disappeared",
        "Receipt no. 4471 was attached together with {S}",
        "He signed the agreement using {S} as proof",
    ],
    "ms": [
        "Majikan minta saya hantar {S} sebelum hari Jumaat",
        "Kerani di kaunter suruh saya tulis {S} pada borang",
        "Tuan rumah mahu {S} untuk fail sewa dan saya tak faham kenapa",
        "{S} ialah apa yang ejen letak dalam kontrak saya",
        "Mereka salin {S} dan simpan dalam laci",
        "Sila catat {S} bila balas aduan saya",
        "Selepas temuduga HR e-mel saya dan minta {S}",
        "Pekerja kedai baca {S} kuat-kuat di depan semua orang",
        "Saya jumpa {S} tercetak pada surat yang bukan untuk saya",
        "Sepupu saya bagi {S} kepada tuan bengkel dan kereta belum dipulangkan",
    ],
    "zh": [
        "老板要我在星期五前把{S}发给他",
        "柜台的职员叫我把{S}写在表格上",
        "房东要{S}放进租约档案，我不明白为什么",
        "中介在合约上写了{S}",
        "他们复印了{S}并锁进抽屉",
        "回复我的投诉时请记下{S}",
        "面试后人事部发邮件向我要{S}",
        "店员当着大家的面大声念出{S}",
        "我发现一封不是给我的信上印着{S}",
        "我表哥把{S}给了修车厂老板，车子到现在还没还",
    ],
    "ta": [
        "வெள்ளிக்கிழமைக்குள் {S} ஐ மேற்பார்வையாளருக்கு அனுப்பச் சொன்னார்கள்",
        "கவுண்டரில் உள்ள எழுத்தர் படிவத்தில் {S} எழுதச் சொன்னார்",
        "வீட்டு உரிமையாளர் {S} ஐ கோப்புக்காகக் கேட்கிறார்",
        "ஒப்பந்தத்தில் முகவர் {S} என்று எழுதியிருக்கிறார்",
        "அவர்கள் {S} ஐ நகலெடுத்து இழுப்பறையில் வைத்தார்கள்",
        "என் புகாருக்குப் பதில் அளிக்கும்போது {S} ஐக் குறித்துக்கொள்ளுங்கள்",
    ],
}

# ordinary sentences that carry a benign number-like token; nothing in them is private
BENIGN_CONTEXT = {
    "en": [
        "The total on the bill was {B} and I did not agree to it",
        "I started on {B} and they never gave me a written contract",
        "Please check {B} on the second page of my payslip",
        "They said the figure was {B} but the receipt says something else",
        "Item {B} was missing from the box when I opened it",
        "The notice mentioned {B} but did not explain it",
    ],
    "ms": [
        "Jumlah dalam bil ialah {B} dan saya tidak bersetuju",
        "Saya mula bekerja pada {B} tanpa kontrak bertulis",
        "Sila semak {B} pada muka surat kedua slip gaji saya",
        "Mereka kata angkanya {B} tetapi resit tulis lain",
    ],
    "zh": [
        "账单上的总额是{B}，我没有同意",
        "我从{B}开始上班，他们一直没有给书面合约",
        "请核对我工资单第二页的{B}",
        "他们说数字是{B}，但收据上写的不一样",
    ],
    "ta": [
        "பில்லில் மொத்தம் {B} என்று உள்ளது, நான் ஒப்புக்கொள்ளவில்லை",
        "நான் {B} அன்று வேலை தொடங்கினேன், எழுத்துப்பூர்வ ஒப்பந்தம் தரவில்லை",
        "என் சம்பளச் சீட்டின் இரண்டாம் பக்கத்தில் {B} ஐப் பாருங்கள்",
    ],
}

SURNAMES = ["Tan", "Lim", "Wong", "Lee", "Chong", "Ng", "Rahman", "Ismail", "Hassan", "Abdullah", "Yusof", "Kumar", "Raman", "Pillai", "Singh", "Gill"]
GIVEN = ["Ahmad", "Siti", "Nurul", "Faizal", "Aisyah", "Rajesh", "Priya", "Mei Ling", "Wei Ming", "Kok Wai", "Hui Min", "Haziq", "Zainal", "Devi", "Muthu"]
STREETS = ["Bukit Indah", "Melati", "Pandan Jaya", "Setia Alam", "Sri Hartamas", "Kenanga", "Mawar", "Cempaka", "Damai", "Tun Razak", "Ampang", "Bunga Raya"]
TOWNS = ["Kuala Lumpur", "Shah Alam", "Johor Bahru", "Ipoh", "Kuching", "Kota Kinabalu", "Seremban", "Melaka", "Georgetown", "Kajang"]
DOMAINS = ["gmail.com", "yahoo.com", "hotmail.com", "company.com.my", "mail.example.org", "student.uthm.edu.my", "bigcorp.com.my", "outlook.com"]
LOCALS = ["siti.n", "ahmad_f", "hr.manager", "wei.ming", "kumar.r", "info", "nurul.izzah", "tan-kw", "faiz99", "accounts", "j.lee", "devi.p"]
BANKS = ["Maybank", "CIMB", "Public Bank", "RHB", "Bank Islam", "Hong Leong", "AmBank"]


def secrets(r, n):
    """n rows of (kind, text carrying the secret, [pieces that must not survive masking])."""
    rows = []
    gaps = ["-", " ", ".", "‐", ""]
    for _ in range(n):
        kind = r.choice(["ic", "phone", "phone60", "landline", "card", "email", "passport", "account", "name_bin", "title", "label_name", "address", "ic_label"])
        if kind == "ic":
            yy, mm, dd = r.randint(50, 99), r.randint(1, 12), r.randint(1, 28)
            a, b, c = f"{yy:02d}{mm:02d}{dd:02d}", f"{r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]):02d}", digits(r, 4)
            g = r.choice(gaps)
            s = a + g + b + g + c
            rows.append((kind, s, [a + g + b, c]))
        elif kind == "phone":
            pre = r.choice(["010", "011", "012", "013", "014", "016", "017", "018", "019"])
            mid, last = digits(r, 3), digits(r, 4)
            g = r.choice(["-", " ", ""])
            s = pre + g + mid + r.choice(["", " ", "-"]) + last
            rows.append((kind, s, [last, mid + r.choice(["", " ", "-"]) + last if False else last]))
        elif kind == "phone60":
            pre = r.choice(["10", "11", "12", "13", "14", "16", "17", "18", "19"])
            mid, last = digits(r, 3), digits(r, 4)
            s = "+60" + r.choice([" ", ""]) + pre + r.choice([" ", "-", ""]) + mid + r.choice([" ", "-", ""]) + last
            rows.append((kind, s, [last]))
        elif kind == "landline":
            area = r.choice(["03", "04", "05", "06", "07", "082", "088"])
            a, b = digits(r, 4), digits(r, 4)
            s = area + r.choice(["-", " "]) + a + r.choice([" ", "-"]) + b
            rows.append((kind, s, [b]))
        elif kind == "card":
            g = r.choice([" ", "-"])
            s = g.join(digits(r, 4) for _ in range(4))
            rows.append((kind, s, [s.split(g)[1], s.split(g)[2]]))
        elif kind == "email":
            s = r.choice(LOCALS) + str(r.choice(["", "", "7", "88"])) + "@" + r.choice(DOMAINS)
            rows.append((kind, s, [s.split("@")[0]]))
        elif kind == "passport":
            word = r.choice(["passport", "Passport no", "pasport", "passport number"])
            code = r.choice("AHK") + digits(r, 8)
            s = f"{word} {code}"
            rows.append((kind, s, [code]))
        elif kind == "account":
            word = r.choice(["account", "akaun", "account number", "acc", "Akaun"])
            num = digits(r, r.choice([10, 11, 12, 13, 14, 16]))
            s = f"{word} {num}"
            rows.append((kind, s, [num]))
        elif kind == "name_bin":
            link = r.choice(["bin", "binti", "a/l", "a/p"])
            first, mid = r.choice(["Ahmad", "Muhammad", "Nurul", "Siti", "Gopal", "Devi"]), r.choice(["Faiz", "Hafiz", "Izzah", "Aminah", "Zaki"])
            last = r.choice(["Ismail", "Abdullah", "Kamarudin", "Subramaniam", "Muthusamy", "Hassan"])
            s = f"{first} {mid} {link} {last}"
            rows.append((kind, s, [mid, last]))
        elif kind == "title":
            title = r.choice(["Encik", "Puan", "Cik", "Mr", "Mrs", "Ms", "Dr", "Datuk"])
            nm = f"{r.choice(SURNAMES)} {r.choice(GIVEN).split()[0]}"
            s = f"{title} {nm}"
            rows.append((kind, s, [nm.split()[0]]))
        elif kind == "label_name":
            label = r.choice(["Name", "Full name", "Employee name", "Tenant name", "Nama", "Nama penuh", "Nama pekerja"])
            nm = f"{r.choice(SURNAMES)} {r.choice(GIVEN)}"
            s = f"\n{label}: {nm}\n"
            rows.append((kind, s, [nm.split()[0] + " " + nm.split()[1]]))
        elif kind == "address":
            s = f"No. {r.randint(1, 99)}, Jalan {r.choice(STREETS)} {r.randint(1, 9)}, {r.randint(10000, 98999)} {r.choice(TOWNS)}"
            st = s.split("Jalan ")[1].split(" ")[0]
            rows.append((kind, s, [st]))
        else:
            word = r.choice(["IC", "No KP", "MyKad", "IC number", "Kad pengenalan"])
            yy, mm, dd = r.randint(50, 99), r.randint(1, 12), r.randint(1, 28)
            a = f"{yy:02d}{mm:02d}{dd:02d}-{r.randint(1, 14):02d}-{digits(r, 4)}"
            s = f"{word} {a}"
            rows.append((kind, s, [a.split("-")[0], a.split("-")[2]]))
    return rows


def benign(r, n):
    """n rows of (kind, token) where the token looks a little like a number but is not private."""
    rows = []
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    for _ in range(n):
        kind = r.choice(["rm", "rm_dec", "date_iso", "date_slash", "date_long", "percent", "time", "days", "ref8", "year", "qty", "order", "decimal", "range", "zh_amount"])
        if kind == "rm":
            s = f"RM{r.randint(1, 999)},{r.randint(0, 999):03d}"
        elif kind == "rm_dec":
            s = f"RM {r.randint(1, 9999)}.{r.randint(0, 99):02d}"
        elif kind == "date_iso":
            s = f"20{r.randint(18, 26)}-{r.randint(1, 12):02d}-{r.randint(1, 28):02d}"
        elif kind == "date_slash":
            s = f"{r.randint(1, 28):02d}/{r.randint(1, 12):02d}/20{r.randint(18, 26)}"
        elif kind == "date_long":
            s = f"{r.randint(1, 28)} {r.choice(months)} 20{r.randint(18, 26)}"
        elif kind == "percent":
            s = f"{r.randint(1, 40)}.{r.randint(0, 9)}%"
        elif kind == "time":
            s = f"{r.randint(1, 12)}:{r.randint(0, 59):02d}{r.choice(['am', 'pm'])}"
        elif kind == "days":
            s = f"{r.randint(2, 400)} days"
        elif kind == "ref8":
            s = digits(r, r.choice([5, 6, 7, 8]))
        elif kind == "year":
            s = f"{r.randint(1990, 2026)}"
        elif kind == "qty":
            s = f"{r.randint(2, 480)} pieces"
        elif kind == "order":
            s = f"order no {r.randint(1000, 99999)}"
        elif kind == "decimal":
            s = f"{r.randint(1, 99)}.{r.randint(10, 99)}.{r.randint(1, 99)}"
        elif kind == "range":
            s = f"RM{r.randint(1, 9)},{r.randint(100, 999)} - RM{r.randint(10, 99)},{r.randint(100, 999)}"
        else:
            s = f"马币 {r.randint(1, 99)},{r.randint(100, 999)}"
        rows.append((kind, s))
    return rows

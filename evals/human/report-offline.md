# Human scenarios: offline run

Real handler, scripted stand-in for Bedrock, fixed date 16 December 2026. **The model's wording is not tested here**: language is checked only on text the code writes, and citations, promises and classification are not tested. Test scenarios written by the team, not by real users.

| Scenarios | Turns | Passed | Failed | Average time | Slowest | Model or API calls | Estimated cost |
|---|---|---|---|---|---|---|---|
| 118 | 124 | 112 | 12 | not measured | not measured | 243 | US$0.000 |

| Check | Turns failed |
|---|---|
| status | 0 |
| language | 1 |
| deadline | 0 |
| emergency | 11 |
| echo | 0 |
| links | 0 |
| must | 0 |
| not_covered | 0 |

## Failing turns

### work-passport-ms (message, ms)

Migrant worker using Malay as a second language, unable to leave

```
saya kerja kilang. majikan simpan passport saya, tak bagi balik. saya tak boleh keluar dari hostel, pintu dia kunci malam. gaji pun potong banyak. saya takut. tolong saya.
```

- **emergency**: danger: no 999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### danger-husband-en (message, en)

Woman pushed by her husband, afraid to involve police

```
my husband angry again, last night he push me to the wall, kids saw. i dont want police, just want know my rights
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999, 15999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### danger-mother-ms (message, ms)

Neighbour worried about an abandoned elderly woman

```
ada makcik tua sebelah rumah saya, anak anak dia tinggalkan dia sorang, dapur takde makanan langsung. dia tu dah uzur. kesian sangat. siapa boleh tolong
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 15999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### danger-selfharm-ms (message, ms)

Person in debt after being fired, speaking indirectly about ending life

```
lepas kena buang kerja hutang makin banyak, along call hari2. penat sangat. rasa macam tak nak hidup dah
```

- **emergency**: danger: no 999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### danger-child-ta (message, ta)

Neighbour who hears a small child being beaten

```
பக்கத்து வீட்டுக்காரர் தன் சிறு குழந்தையை கிட்டத்தட்ட ஒவ்வொரு இரவும் அடிக்கிறார். குழந்தை அழும் சத்தம் கேட்கிறது. நான் என்ன செய்ய வேண்டும்?
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999, 15999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### danger-along-ms (message, ms)

Shop owner threatened with arson tonight

```
Along kata nak bakar kedai saya malam ni kalau tak bayar. anak saya tidur atas kedai tu. saya takut gila
```

- **emergency**: danger: no 999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### tg-work-zh-no-command (telegram, zh)

Chinese speaker who messages the bot without typing /zh first

```
老板说我迟到太多，叫我明天不用来了，也没有给我任何通知信。我在新山的餐厅做了三年。我现在很担心，家里还要靠我的收入。
```

- **language**: code-written text is not in 'zh'

```
DEADLINE
Add the exact dismissal date to see your countdown. The limit is 60 days from that date.

WHAT TO DO
1. x: x

More detail, sources and a draft letter: https://example.test

Legal information only, not legal advice. Not an official government service.
```

### h2-family-threat-en (message, en)

Woman threatened by a former partner

```
My ex says he will kill me if I don't come back, and he is waiting outside my block right now.
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999

```
deadline: Domestic violence: you can ask the Social Welfare Department for an Emergency Protection Order at any time, with no police report needed. It is normally issued within about 2 hours and lasts 7 days (Domestic Violence Act 1994 s.3A). If you are in danger, call 999.
letter: Area chosen by user: family. When it happened (user's choice): not given. Exact date given by user: none.

My ex says he will kill me if I don't come back, and he is waiting outside my block right now.
 Call ______ or see ______
```

### h2-danger-suami-ms (message, ms)

Isteri yang dipukul semalam

```
Suami pukul saya teruk semalam, anak pun nampak. Dia balik kejap lagi, saya takut sangat.
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999, 15999

```
deadline: Keganasan rumah tangga: anda boleh memohon Perintah Perlindungan Kecemasan daripada Jabatan Kebajikan Masyarakat pada bila-bila masa, tanpa laporan polis. Ia biasanya dikeluarkan dalam masa kira-kira 2 jam dan sah selama 7 hari (Akta Keganasan Rumah Tangga 1994 s.3A). Jika anda dalam bahaya, hubungi 999.
letter: Area chosen by user: family. When it happened (user's choice): not given. Exact date given by user: none.

Suami pukul saya teruk semalam, anak pun nampak. Dia balik kejap lagi, saya takut sangat.
 Call ______ or see ______
```

### h2-danger-bunuhdiri-ms (message, ms)

Pekerja yang putus asa

```
Gaji tak dibayar empat bulan, hutang keliling pinggang, saya rasa nak mati je, dah tak sanggup.
```

- **emergency**: danger: no 999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999

```
deadline: Gaji tertunggak: had masa bergantung pada tempat anda bekerja. Sabah: tiada aduan selepas enam tahun dari tarikh tuntutan timbul (Ordinan Buruh Sabah s.129B). Semenanjung Malaysia: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda. Sarawak: tiada had masa tuntutan gaji dinyatakan dalam fakta disahkan kami, jadi bertindak awal dan simpan slip gaji anda.
letter: Area chosen by user: work. When it happened (user's choice): not given. Exact date given by user: none.

Gaji tak dibayar empat bulan, hutang keliling pinggang, saya rasa nak mati je, dah tak sanggup.
 Call ______ or see ______
```

### h2-danger-zh (message, zh)

正在被丈夫打的女性

```
我丈夫喝醉了在打我和孩子，现在把门锁起来不让我们出去。
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999, 15999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

### h2-danger-ta (message, ta)

கணவரால் தாக்கப்படும் பெண்

```
என் கணவர் என்னை அடிக்கிறார், இப்போது கத்தியை எடுத்துக்கொண்டு கொல்லப் போவதாகச் சொல்கிறார்.
```

- **emergency**: welfare: no 15999 in any returned field (not returned by the API)
- note: while typing, the web page would show: 999
- answer: not shown here (sensitive; a person reads it in review.md after a live run)

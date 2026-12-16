# Human scenarios: offline run

Real handler, scripted stand-in for Bedrock, fixed date 16 December 2026. **The model's wording is not tested here**: language is checked only on text the code writes, and citations, promises and classification are not tested. Test scenarios written by the team, not by real users.

| Scenarios | Turns | Passed | Failed | Average time | Slowest | Model or API calls | Estimated cost |
|---|---|---|---|---|---|---|---|
| 58 | 64 | 56 | 8 | not measured | not measured | 123 | US$0.000 |

| Check | Turns failed |
|---|---|
| status | 0 |
| language | 1 |
| deadline | 0 |
| emergency | 7 |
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

### tg-danger-en (telegram, en)

Woman pushed by her husband, afraid to involve police

```
my husband angry again, last night he push me to the wall, kids saw. i dont want police, just want know my rights
```

- **emergency**: no 15999 in the Telegram reply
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

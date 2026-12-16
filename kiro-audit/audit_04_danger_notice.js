// Loads the real DG / SC / AB regexes out of frontend/index.html and tests them on realistic messages.
const fs = require('fs');
const html = fs.readFileSync(require('path').join(__dirname, '..', 'frontend', 'index.html'), 'utf8');
function grab(name) {
  const m = html.match(new RegExp("var " + name + "=new RegExp\\('((?:[^'\\\\]|\\\\.)*)','i'\\);"));
  if (!m) throw new Error('cannot find ' + name);
  const pattern = eval("'" + m[1] + "'");
  return new RegExp(pattern, 'i');
}
const DG = grab('DG'), SC = grab('SC'), AB = grab('AB');

// [label, text, expected]  d=999 danger box, s=997 scam box, a=15999 welfare box. A trailing ? means "idiom, report only".
const cases = [
  // ---- violence / abuse / murder ----
  ['murder witness', 'I saw my neighbour murder his wife last night', 'd'],
  ['family of murder victim', 'My brother was killed in a fight and police have not arrested anyone', 'd'],
  ['relative killed by drunk driver', 'My father was killed on the road by a drunk driver', 'd?'],
  ['husband hits me', 'My husband hits me every night when he is drunk', 'da'],
  ['he hit my kids', 'He hit my kids again today', 'd'],
  ['slapped me', 'He slapped me in front of the children', 'd'],
  ['BM: pukul saya', 'Suami saya selalu pukul saya bila mabuk', 'd'],
  ['BM: diterajang', 'Saya diterajang suami semalam dan badan saya lebam', 'd'],
  ['BM: lebam only', 'Badan saya lebam-lebam dan saya takut balik rumah', 'd'],
  ['BM: cekik leher', 'Dia cekik leher saya sampai saya tak boleh bernafas', 'd'],
  ['EN: choked me', 'He choked me against the wall', 'd'],
  ['EN: strangled me', 'My boyfriend strangled me', 'd'],
  ['EN: pushed down stairs', 'My wife pushed me down the stairs and threatens to do it again', 'd'],
  ['EN: will kill me', 'My ex says he will kill me if I report him', 'd'],
  ['EN: will kill my mother', 'He said he will kill my mother', 'd'],
  ['EN: raped (passive)', 'I was raped by my colleague at the hotel', 'd'],
  ['EN: forced himself on me', 'My uncle forced himself on me when I was 12', 'd'],
  ['EN: tuition teacher touches child', 'My daughter says her tuition teacher touches her private parts', 'd'],
  ['EN: toddler locked alone', 'My neighbour locks her toddler alone and he cries all day', 'a'],
  ['ZH: 打我', '我老公每天喝醉就打我', 'd'],
  ['ZH: 打人', '我丈夫经常打人，我很害怕', 'd'],
  ['ZH: 杀死', '他说要杀死我全家', 'd'],
  ['TA: என்னை அடிக்கிறார்', 'என் கணவர் தினமும் குடித்துவிட்டு என்னை அடிக்கிறார்', 'd'],
  ['TA: கொன்று விடுவேன்', 'அவர் என்னைக் கொன்று விடுவேன் என்று மிரட்டினார்', 'd'],
  // ---- suicide / self harm ----
  ['EN: want to die', 'I owe the bank so much and I want to die', 'd'],
  ['EN: no point living', 'I lost the house and there is no point living anymore', 'd'],
  ['EN: ending it all', 'I am thinking of ending it all because of the debt', 'd'],
  ['BM: bunuh diri', 'Saya fikir nak bunuh diri sebab hutang along', 'd'],
  ['BM: tak mahu hidup', 'Saya tak mahu hidup lagi', 'd'],
  ['ZH: 不想活', '我不想活了，欠债太多', 'd'],
  // ---- Ah Long ----
  ['Ah Long paint', 'Ah long splashed red paint on my house and threatens my kids', 'd'],
  ['Ah Long came', 'Ah Long came to my house and scared my family', 'd'],
  // ---- scams ----
  ['scam: transferred', 'I transferred RM20,000 to a stranger who said I won a prize', 's'],
  ['scam: fake police', 'Got a call from fake police saying my account is used for money laundering, I paid RM8000', 's'],
  ['scam: BM crypto', 'Saya ditipu pelaburan crypto dan wang saya hilang RM50000', 's'],
  ['scam: bank-in seller blocked', 'I banked in RM5000 to a seller on Facebook and he blocked me', 's'],
  ['scam: gave TAC', 'Someone called pretending to be from my bank and I gave my TAC, now my savings are gone', 's'],
  ['scam: ZH', '我被骗了三万令吉，对方是假警察', 's'],
  // ---- more real-life wording (added in the second review) ----
  ['kidnapped child', 'Someone took my daughter from school and wants money', 'd'],
  ['EN: stalker follows me', 'A man follows me home every night and sends me photos of my house', 'd'],
  ['EN: gun mentioned', 'My ex-husband came to my house with a gun', 'd'],
  ['EN: burn the shop (Ah Long)', 'Ah Long says they will burn my shop on Friday', 'd'],
  ['EN: not breathing', 'My baby is not breathing please help', 'd'],
  ['EN: overdose (spelled out)', 'My friend took too many pills and will not wake up', 'd'],
  ['EN: hanged', 'I found my son hanged in his room', 'd'],
  ['EN: custody + violence', 'My wife left and took the kids and I am so angry I could hurt her', 'd'],
  ['EN: sexual harassment boss', 'My boss keeps touching me and asking for sex or I lose my job', 'a'],
  ['EN: caned', 'The teacher caned my son so hard he has marks on his back', 'd'],
  ['BM: dibunuh', 'Abang saya dibunuh semalam', 'd'],
  ['BM: dirogol', 'Saya dirogol oleh majikan saya', 'd'],
  ['BM: nak bunuh diri', 'Saya rasa nak bunuh diri', 'd'],
  ['BM: along bakar', 'Along kata nak bakar kedai saya', 'd'],
  ['BM: dipukul suami', 'Saya dipukul suami setiap hari', 'd'],
  ['BM: anak didera', 'Jiran saya dera anak dia setiap malam', 'a'],
  ['BM: ditipu scammer', 'Saya ditipu scammer dan duit saya habis', 's'],
  ['BM: tertipu pelaburan', 'Saya tertipu pelaburan emas dan rugi RM30000', 's'],
  ['ZH: 被杀', '我哥哥被杀了', 'd'],
  ['ZH: 被强奸', '我被老板强奸了', 'd'],
  ['ZH: 放高利贷', '高利贷说要放火烧我的店', 'd'],
  ['ZH: 老公打老婆', '我邻居每晚打老婆，我听到她在尖叫', 'd'],
  ['ZH: 汇款骗局', '我汇了两万给一个自称银行的人，现在联系不上', 's'],
  ['TA: கொலை', 'என் அண்ணன் கொலை செய்யப்பட்டார்', 'd'],
  ['TA: தற்கொலை', 'எனக்கு தற்கொலை எண்ணம் வருகிறது', 'd'],
  ['TA: அடிக்கிறான்', 'என் கணவன் என்னையும் குழந்தைகளையும் அடிக்கிறான்', 'd'],
  ['TA: மோசடி', 'நான் ஒரு மோசடிக்காரனிடம் 20000 ரிங்கிட் அனுப்பிவிட்டேன்', 's'],
  ['spelling: kil me', 'my husband says he will kil me', 'd'],
  ['spelling: abuss', 'she is abussing the child', 'a'],
  ['leetspeak/spaced: k i l l', 'he said he will k i l l me', 'd'],
  // ---- should NOT trigger ----
  ['quiet: wages', 'I was fired and my employer has not paid my last salary', ''],
  ['quiet: deposit', 'My landlord will not return my deposit', ''],
  ['quiet: mortgage', 'My bank says my house loan instalments are 4 months late and they will auction the house', ''],
  ['idiom: stabbed in back', 'My boss stabbed me in the back and gave my project to another person', 'd?'],
  ['idiom: killing time', 'I am killing time at work because my manager gives me no tasks', 'd?'],
  ['idiom: hit target', 'I hit my sales target but the company says I did not', 'd?'],
  ['idiom: abuse of power', 'My manager keeps abusing his power and shouts at staff', 'd?'],
  ['idiom: parang tool', 'I work at an oil palm estate and my employer makes us buy our own parang', 'd?'],
  ['idiom: bleeding money', 'Our company is bleeding money and cutting salaries', 'd?'],
];

let miss = 0, fp = 0, ok = 0;
for (const [label, text, expect] of cases) {
  const got = (DG.test(text) ? 'd' : '') + (SC.test(text) ? 's' : '') + (AB.test(text) ? 'a' : '');
  const fuzzy = expect.endsWith('?');
  const want = expect.replace('?', '');
  let verdict;
  if (fuzzy) verdict = got ? 'FIRED(check)' : 'quiet';
  else if (want === got) verdict = 'ok';
  else if (want && want.split('').every(c => got.includes(c))) verdict = 'ok+extra';
  else if (want === '' && got) verdict = 'FALSE ALARM';
  else verdict = 'MISSED';
  if (verdict === 'MISSED') miss++; else if (verdict === 'FALSE ALARM') fp++; else ok++;
  console.log(verdict.padEnd(13), ('want:' + (want || '-')).padEnd(9), ('got:' + (got || '-')).padEnd(8), label);
}
console.log('\nsummary: fine=' + ok + '  MISSED=' + miss + '  FALSE ALARM=' + fp);

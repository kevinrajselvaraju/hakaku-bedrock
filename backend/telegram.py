"""Telegram webhook (POST /telegram). Uses the same analysis as /analyze. Nothing is stored.

Because nothing is stored, there is no saved language: a message is English unless it starts with /bm.
Message text, chat IDs and the bot token are never logged.
"""
import concurrent.futures
import hmac
import json
import os
import urllib.request

import boto3

import app

# Telegram sends an update again when the webhook is slow, so give up and say so well before that.
BUDGET_SECONDS = 22
MAX_REPLY = 4000

TEXT = {
    "en": {
        "start": "HAK AKU – know your rights in Malaysia.\n\nTell me what happened, in your own words. Add the date "
                 "if you know it. For Bahasa Malaysia, start your message with /bm.\n\nDo not send your IC number, "
                 "phone number or bank details.",
        "help": "Send one message describing what happened, with the date if you know it.\n"
                "Example: I was fired on 1 December and my employer has not paid my last salary.\n"
                "/bm before your message: reply in Bahasa Malaysia\n/en: reply in English\n\n"
                "Your message is sent to an AI on Amazon Bedrock, which may process it outside Malaysia. We do not "
                "store it. Telegram keeps your chat under its own rules.",
        "notice": "Run by Team Spark Surge from UTHM. By sending a message you agree that it, including any health, offence or other "
                  "sensitive details, is sent to Amazon Web Services and the AI on Amazon Bedrock, possibly outside "
                  "Malaysia. Giving details is your choice. Questions: a@sample.com\nPrivacy notice: ",
        "deadline": "DEADLINE", "actions": "WHAT TO DO", "agency": "WHERE TO GO",
        "more": "More detail, sources and a draft letter: ", "text": "Please send your message as text.",
    },
    "ms": {
        "start": "HAK AKU – ketahui hak anda di Malaysia.\n\nCeritakan apa yang berlaku dengan perkataan anda "
                 "sendiri. Sertakan tarikh jika tahu. Mulakan mesej dengan /bm untuk jawapan dalam Bahasa Malaysia."
                 "\n\nJangan hantar nombor kad pengenalan, telefon atau butiran bank.",
        "help": "Hantar satu mesej tentang apa yang berlaku, dengan tarikh jika tahu.\n"
                "Contoh: /bm Saya dipecat pada 1 Disember dan majikan belum bayar gaji terakhir saya.\n"
                "/bm sebelum mesej: jawapan dalam Bahasa Malaysia\n/en: jawapan dalam Bahasa Inggeris\n\n"
                "Mesej anda dihantar kepada AI di Amazon Bedrock, yang mungkin memprosesnya di luar Malaysia. Kami "
                "tidak menyimpannya. Telegram menyimpan sembang anda mengikut peraturannya sendiri.",
        "notice": "Dikendalikan oleh Team Spark Surge from UTHM. Dengan menghantar mesej, anda bersetuju ia, termasuk butiran kesihatan, "
                  "kesalahan atau butiran sensitif lain, dihantar kepada Amazon Web Services dan AI di Amazon Bedrock, "
                  "mungkin di luar Malaysia. Memberi butiran ialah pilihan anda. Soalan: a@sample.com\nNotis privasi: ",
        "deadline": "TARIKH AKHIR", "actions": "APA PERLU DIBUAT", "agency": "KE MANA PERLU PERGI",
        "more": "Butiran lanjut, sumber dan draf surat: ", "text": "Sila hantar mesej dalam bentuk teks.",
    },
}

_secrets = {}


def secret(env_name):
    """A SecureString from Parameter Store, read once per running copy."""
    name = os.environ[env_name]
    if name not in _secrets:
        found = boto3.client("ssm").get_parameter(Name=name, WithDecryption=True)
        _secrets[name] = found["Parameter"]["Value"]
    return _secrets[name]


def parse(text):
    """Split a message into (command, language, rest). command is "" for an ordinary message."""
    command, lang, rest = "", "en", text.strip()
    while rest.startswith("/"):
        word, _, rest = rest.partition(" ") if "\n" not in rest.split(" ")[0] else rest.partition("\n")
        rest = rest.strip()
        word = word.split("@")[0].lower()  # "/help@MyBot" is /help
        if word in ("/bm", "/en"):
            lang = "ms" if word == "/bm" else "en"
        else:
            command = word
    return command, lang, rest


def format_reply(data, lang):
    t = TEXT[lang]
    parts = [f"{t['deadline']}\n{data['deadline'].get('headline', '')}"]
    steps = [f"{i}. {x['step']}: {x['detail']}" for i, x in enumerate(data["action_plan"][:3], 1)]
    parts.append(t["actions"] + "\n" + "\n".join(steps))
    agency = " – ".join(v for v in (data["agency"].get("name"), data["agency"].get("how")) if v)
    if agency:
        parts.append(f"{t['agency']}\n{agency}")
    tail = []
    site = os.environ.get("SITE_URL", "")
    if site.startswith("https://"):
        tail.append(t["more"] + site)
    tail.append(app.DISCLAIMER[lang])
    tail = "\n\n".join(tail)
    # Cut the middle, never the link or the disclaimer.
    return "\n\n".join(parts)[:MAX_REPLY - len(tail) - 2] + "\n\n" + tail


def analyse_message(text, lang):
    """The reply for one situation, using the same steps as POST /analyze."""
    ctx, error = app.prepare({"situation": text, "language": lang})
    if error:
        body = json.loads(error["body"])
        return body.get("message") or app.BUSY[lang]
    data, usage, model_used = app.analyse(ctx["system"], ctx["user"], ctx["retry_until"])
    return format_reply(app.finish(ctx, data, usage, model_used, ctx["started"]), lang)


def reply_for(message):
    command, lang, rest = parse(message.get("text") or "")
    t = TEXT[lang]
    if "text" not in message:
        return t["text"] + "\n" + TEXT["ms"]["text"]
    if command in ("/start", "/help") or not rest:
        key = "start" if command == "/start" else "help"
        langs = ("ms",) if lang == "ms" else ("en", "ms")
        page = os.environ.get("SITE_URL", "").rstrip("/") + "/privacy.html"
        return "\n\n———\n\n".join(
            f"{TEXT[x][key]}\n\n{TEXT[x]['notice']}{page}{'#ms' if x == 'ms' else ''}\n\n{app.DISCLAIMER[x]}"
            for x in langs)
    pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
    try:
        return pool.submit(analyse_message, rest, lang).result(timeout=BUDGET_SECONDS)
    except app.Blocked:
        return app.BLOCKED
    except Exception as e:  # noqa: BLE001 - log type only, never user text
        print(json.dumps({"event": "telegram_error", "error": type(e).__name__}))
        return app.BUSY[lang]
    finally:
        pool.shutdown(wait=False)


def send(chat_id, text):
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{secret('TOKEN_PARAM')}/sendMessage",
        data=json.dumps({"chat_id": chat_id, "text": text, "disable_web_page_preview": True}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=4):  # noqa: S310 - fixed https address
        pass


def answer(code):
    return {"statusCode": code, "body": ""}


def handler(event, context=None):
    headers = {k.lower(): v for k, v in (event.get("headers") or {}).items()}
    given = headers.get("x-telegram-bot-api-secret-token") or ""
    try:
        expected = secret("SECRET_PARAM")
    except Exception as e:  # noqa: BLE001 - not set up yet
        print(json.dumps({"event": "telegram_error", "error": type(e).__name__}))
        return answer(403)
    if not expected or not hmac.compare_digest(given.encode("utf-8"), expected.encode("utf-8")):
        return answer(403)
    try:
        message = json.loads(event.get("body") or "{}").get("message")
        chat = message["chat"]
        # Private chats only: a personal legal situation should not be answered into a group.
        if chat["type"] != "private":
            return answer(200)
        send(chat["id"], reply_for(message))
    except Exception as e:  # noqa: BLE001 - always 200 so Telegram does not resend; type only, the URL holds the token
        print(json.dumps({"event": "telegram_error", "error": type(e).__name__}))
    return answer(200)

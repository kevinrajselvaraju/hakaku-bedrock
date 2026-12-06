# Telegram bot

The bot answers a private message with the deadline, three actions, the agency and a link to the site. It uses the
same analysis as the website. We store nothing; Telegram keeps the chat under its own rules.

The bot token and the webhook secret live only in AWS Systems Manager Parameter Store. Never put them in the
repository, a screenshot, the video or the deck.

## Set up once

1. In Telegram, message `@BotFather`, send `/newbot` and follow the questions. It gives you a token.
2. Deploy the stack (`.\deploy.ps1 -Stage prod`) with your usual SSO session. Note the `API` address it prints.
3. In the AWS console open **Systems Manager > Parameter Store** in `ap-southeast-5` and create two parameters,
   both of type **SecureString** with the default key:
   - `/hakaku/telegram/bot-token`: the token from BotFather.
   - `/hakaku/telegram/webhook-secret`: a long random string you make up (letters, digits, `_` and `-`, 32 or more).

   These names are for production. For staging use `/hakaku-staging/telegram/...` and a second test bot, because
   a bot can send its messages to only one address.
4. Tell Telegram where to send messages. In PowerShell, paste each value only when asked, so it is not saved in your
   command history:

```powershell
$token = Read-Host "Bot token"
$secret = Read-Host "Webhook secret"
$api = Read-Host "API address"
Invoke-RestMethod -Method Post -Uri "https://api.telegram.org/bot$token/setWebhook" -Body @{ url = "$api/telegram"; secret_token = $secret; allowed_updates = '["message"]' }
```

## Use

- `/start` and `/help`: how it works and the disclaimer, in English and Malay. `/bm /help`, `/zh /help` and `/ta /help` give Malay, Chinese or Tamil only.
- Any other message: answered in English.
- `/bm`, `/zh` or `/ta` before the message: answered in Malay, Chinese or Tamil (`/en` for English). The choice is not remembered, because nothing is stored.
- Include the date it happened to get a countdown, for example `I was fired on 1 December`.

## Check it

Send `I was fired and my employer has not paid my last salary.` The reply should arrive within 25 seconds with a
deadline line and the site link. Then send it with a date and compare the countdown with the website.

## If nothing arrives

- `https://api.telegram.org/bot<token>/getWebhookInfo` shows Telegram's last error. Do not share that address.
- A 403 there means the secret does not match the parameter, or a parameter is missing.
- The function's CloudWatch log shows only error types. Running copies cache both values, so after changing a
  parameter, redeploy or wait for them to be replaced.

## Remove

```powershell
Invoke-RestMethod -Method Post -Uri "https://api.telegram.org/bot$(Read-Host 'Bot token')/deleteWebhook"
```

Then delete the two parameters.

## Who may call the webhook

With WAF on, requests to `/telegram` are blocked unless they come from Telegram's published ranges (`TelegramIpSet` in `infra/template.yaml`). Telegram says these may change. If the bot goes quiet, compare them with <https://core.telegram.org/bots/webhooks>. A manual test call from your own computer is blocked too.

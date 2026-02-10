## Telegram Bot Control
You can control the alarm system directly via Telegram:
* `/on` - Activates the push notifications for sensor events.
* `/off` - Deactivates the notifications (Silent Mode).
* `/status` - Get a real-time report of all sensor states.

### Setup Telegram
1. Create a bot with [@BotFather](https://t.me/botfather) and get the token.
2. Get your Chat ID with [@userinfobot](https://t.me/userinfobot).
3. Add `TG_TOKEN` and `TG_CHAT_ID` to your `.env` file.

**Note:** Ensure your `TG_TOKEN` and `TG_CHAT_ID` are set in the `.env` file before running `telegram_bot.py`.

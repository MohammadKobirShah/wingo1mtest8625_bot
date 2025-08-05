# Wingo 1m Prediction Telegram Bot (Render Webhook Version)
# Uses: https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json
# Hosting: Render.com
# Framework: python-telegram-bot + Flask

import requests
from flask import Flask, request
from telegram import Bot, Update, ParseMode
from telegram.ext import Dispatcher, CommandHandler, CallbackContext
import os

# === CONFIG ===
BOT_TOKEN = os.environ.get("BOT_TOKEN")
WEBHOOK_URL = os.environ.get("WEBHOOK_URL")  # https://your-app-name.onrender.com
API_URL = 'https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json'

bot = Bot(token=BOT_TOKEN)
app = Flask(__name__)
dp = Dispatcher(bot, None, workers=0, use_context=True)

# === PREDICTION LOGIC ===
def fetch_history():
    try:
        response = requests.post(API_URL, json={"pageIndex": 1, "pageSize": 20})
        data = response.json()
        return data['data']['list']
    except Exception as e:
        print("Error fetching history:", e)
        return []

def predict_next(history):
    if not history:
        return "⚠️ *No data available to predict.*"

    last_5 = [int(row['number']) for row in history[:5]]
    avg = sum(last_5) / len(last_5)
    prediction = "🔴 *Big*" if avg > 13 else "🔵 *Small*"

    msg = f"📊 *Wingo 1M Prediction*\n" + \
          f"────────────────────────────\n" + \
          f"🧠 *Based on last 5 results:* `{last_5}`\n" + \
          f"📈 *Average:* `{avg:.2f}`\n" + \
          f"🎯 *Next Prediction:* {prediction}"
    return msg

# === HANDLERS ===
def start(update: Update, context: CallbackContext):
    text = (
        "👋 *Welcome to the Wingo 1M Prediction Bot!*\n\n"
        "Use /predict to get the next prediction based on recent game results.\n"
        "🔄 Updates every minute based on live data."
    )
    update.message.reply_text(text, parse_mode=ParseMode.MARKDOWN)

def predict(update: Update, context: CallbackContext):
    history = fetch_history()
    result = predict_next(history)
    update.message.reply_text(result, parse_mode=ParseMode.MARKDOWN)

# === ROUTES ===
@app.route(f"/{BOT_TOKEN}", methods=["POST"])
def webhook():
    update = Update.de_json(request.get_json(force=True), bot)
    dp.process_update(update)
    return "ok"

@app.route("/")
def home():
    return "✅ Bot is running on Render!"

# === INIT ===
def setup():
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("predict", predict))
    bot.set_webhook(f"{WEBHOOK_URL}/{BOT_TOKEN}")

if __name__ == '__main__':
    setup()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))

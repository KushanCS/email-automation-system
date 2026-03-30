import os
import requests
from dotenv import load_dotenv
load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def send_telegram_message(text: str):
    print("Sending Telegram message...")

    if not BOT_TOKEN or not CHAT_ID:
        print("Missing token or chat ID")
        return {"ok": False}

    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    data = {
        "chat_id": CHAT_ID,
        "text": text
    }

    response = requests.post(url, json=data)

    print("📨 Telegram response:", response.json())

    return response.json()


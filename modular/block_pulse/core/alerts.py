# block_pulse/core/alerts.py
import requests
import json
import os
from datetime import datetime
from block_pulse.config import BOT_TOKEN, CHAT_ID

MESSAGE_LOG_PATH = "/data/telegram_messages.json"

def send_alert(msg: str):
    if not BOT_TOKEN or not CHAT_ID:
        print("Warning: BOT_TOKEN or CHAT_ID not set.")
        return

    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    try:
        response = requests.post(url, data={
            'chat_id': CHAT_ID,
            'text': msg,
            'parse_mode': 'HTML'
        })

        if response.status_code != 200:
            print("Error sending alert:", response.text)
            return

        # Track message ID and timestamp for cleanup
        data = response.json()
        message_id = data["result"]["message_id"]
        timestamp = datetime.utcnow().isoformat()

        message_entry = {"message_id": message_id, "timestamp": timestamp}

        # Load or create message log
        if os.path.exists(MESSAGE_LOG_PATH):
            with open(MESSAGE_LOG_PATH, "r", encoding="utf-8") as f:
                history = json.load(f)
        else:
            history = []

        history.append(message_entry)

        with open(MESSAGE_LOG_PATH, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)

    except Exception as e:
        print(f"Failed to send alert: {e}")

# block_pulse/utils/telegram_cleanup.py
import os
import json
import requests
from datetime import datetime, timedelta
from block_pulse.config import BOT_TOKEN, CHAT_ID

MESSAGE_LOG = "/data/telegram_messages.json"
DELETE_AFTER_DAYS = 3

def delete_old_messages():
    if not os.path.exists(MESSAGE_LOG):
        print("No message log to clean up.")
        return

    with open(MESSAGE_LOG, "r") as f:
        messages = json.load(f)

    now = datetime.utcnow()
    updated_messages = []

    for entry in messages:
        ts = datetime.fromisoformat(entry["timestamp"])
        if now - ts > timedelta(days=DELETE_AFTER_DAYS):
            message_id = entry["message_id"]
            resp = requests.get(
                f"https://api.telegram.org/bot{BOT_TOKEN}/deleteMessage",
                params={"chat_id": CHAT_ID, "message_id": message_id}
            )
            if resp.status_code == 200:
                print(f"Deleted message {message_id}")
            else:
                print(f"Failed to delete {message_id}: {resp.text}")
        else:
            updated_messages.append(entry)

    with open(MESSAGE_LOG, "w") as f:
        json.dump(updated_messages, f, indent=2)

if __name__ == "__main__":
    delete_old_messages()

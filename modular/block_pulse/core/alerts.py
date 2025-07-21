# block_pulse/core/alerts.py
import requests
from block_pulse.config import BOT_TOKEN, CHAT_ID

def send_alert(msg: str):
    if not BOT_TOKEN or not CHAT_ID:
        print("Warning: Telegram BOT_TOKEN or CHAT_ID not set.")
        return
    url = f'https://api.telegram.org/bot{BOT_TOKEN}/sendMessage'
    requests.post(url, data={
        'chat_id': CHAT_ID,
        'text': msg,
        'parse_mode': 'HTML'
    })

if __name__ == '__main__':
    send_alert('Test alert from Raspberry Pi!')
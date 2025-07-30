# block_pulse/core/alerts.py
import requests
from block_pulse.config import BOT_TOKEN, CHAT_ID

def send_alert(msg: str):
    if not BOT_TOKEN or not CHAT_ID:
        print("Warning: Telegram BOT_TOKEN or CHAT_ID not set.")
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
    except Exception as e:
        print(f"Failed to send alert: {e}")

def send_report(title: str, body: str):
    """Utility wrapper for sending formatted reports."""
    message = f"<b>{title}</b>\n\n{body}"
    send_alert(message)

if __name__ == '__main__':
    send_alert('Test alert from BlockPulse!')

from datetime import datetime
import json
import os
from block_pulse.core.fetch_prices import fetch_prices
from block_pulse.core.alerts import send_alert

DAILY_PRICES_FILE = "daily_prices.json"
ALERTS_LOG_FILE = "alerts.log"

def calculate_daily_change(start_price, end_price):
    if start_price and isinstance(start_price, (float, int)) and isinstance(end_price, (float, int)):
        return ((end_price - start_price) / start_price) * 100
    return 0.0

def load_daily_start_prices():
    if os.path.exists(DAILY_PRICES_FILE):
        with open(DAILY_PRICES_FILE) as f:
            data = json.load(f)
        if data["date"] == datetime.now().strftime("%Y-%m-%d"):
            return data["prices"]
    return None

def extract_top_news():
    today = datetime.now().strftime("%Y-%m-%d")
    positive_news = []
    negative_news = []

    if not os.path.exists(ALERTS_LOG_FILE):
        return ["None"], ["None"]

    with open(ALERTS_LOG_FILE, "r", encoding="utf-8") as log_file:
        for line in log_file:
            if today in line:
                if "NEWS_POSITIVE:" in line:
                    positive_news.append(line.replace("NEWS_POSITIVE:", "").strip())
                elif "NEWS_NEGATIVE:" in line:
                    negative_news.append(line.replace("NEWS_NEGATIVE:", "").strip())

    return positive_news[:3] or ["None"], negative_news[:3] or ["None"]

def create_daily_report():
    today = datetime.now().strftime("%Y-%m-%d")
    final_prices = fetch_prices()
    start_prices = load_daily_start_prices() or final_prices

    # Price changes
    price_report_lines = []
    for asset, end_price in final_prices.items():
        start_price = start_prices.get(asset, end_price)
        change = calculate_daily_change(start_price, end_price)
        arrow = "📈" if change > 0 else "📉" if change < 0 else "➖"
        price_report_lines.append(f"{arrow} {asset}: ${end_price} ({change:+.2f}%)")

    # Extract news
    positive_top, negative_top = extract_top_news()

    # Build Telegram message
    message = f"<b>📊 Daily Report for {today}</b>\n\n"
    message += "<b>Price Movements (24h):</b>\n" + "\n".join(price_report_lines)
    message += "\n\n<b>Top Positive News:</b>\n" + "\n".join(positive_top)
    message += "\n\n<b>Top Negative News:</b>\n" + "\n".join(negative_top)

    send_alert(message)
    print("Daily report sent:\n", message)

if __name__ == "__main__":
    create_daily_report()
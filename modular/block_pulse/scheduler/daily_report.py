from datetime import datetime
import json
import os

from block_pulse.core.fetch_prices import fetch_prices
from block_pulse.core.alerts import send_alert
from block_pulse.config import DAILY_PRICES_FILE, ALERTS_LOG_FILE

def calculate_daily_change(start_price, end_price):
    try:
        if isinstance(start_price, (float, int)) and isinstance(end_price, (float, int)) and start_price not in (0, None):
            return ((end_price - start_price) / start_price) * 100
    except Exception:
        pass
    return 0.0

def load_daily_start_prices():
    if os.path.exists(DAILY_PRICES_FILE):
        with open(DAILY_PRICES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        if data.get("date") == datetime.now().strftime("%Y-%m-%d"):
            return data.get("prices")
    return None

def extract_top_news():
    """
    Parse alerts.log blocks like:

    --- 2025-08-14 15:23:45 ---
    Prices: {...}
    NEWS_POSITIVE: <headline line>
    NEWS_NEGATIVE: <headline line>

    We track the 'current_date' from the last '--- YYYY-MM-DD ... ---' line.
    Collect NEWS_* only when current_date == today.
    """
    today = datetime.now().strftime("%Y-%m-%d")
    positive_news, negative_news = [], []

    if not os.path.exists(ALERTS_LOG_FILE):
        return ["None"], ["None"]

    current_date = None
    with open(ALERTS_LOG_FILE, "r", encoding="utf-8") as log_file:
        for raw in log_file:
            line = raw.rstrip("\n")

            # Header lines look like: --- 2025-08-14 15:23:45 ---
            if line.startswith("--- ") and len(line) >= 14:
                # Extract YYYY-MM-DD safely
                maybe_date = line[4:14]
                if len(maybe_date) == 10 and maybe_date[4] == "-" and maybe_date[7] == "-":
                    current_date = maybe_date
                else:
                    current_date = None
                continue

            if current_date == today:
                if "NEWS_POSITIVE:" in line:
                    # Keep headline as-is (already formatted with emoji/bold in the hourly logger)
                    positive_news.append(line.replace("NEWS_POSITIVE:", "").strip())
                elif "NEWS_NEGATIVE:" in line:
                    negative_news.append(line.replace("NEWS_NEGATIVE:", "").strip())

    return (positive_news[:3] or ["None"], negative_news[:3] or ["None"])

def create_daily_report():
    today = datetime.now().strftime("%Y-%m-%d")

    final_prices = fetch_prices()
    start_prices = load_daily_start_prices() or final_prices  # if missing, still works

    # Price changes
    price_report_lines = []
    for asset, end_price in final_prices.items():
        start_price = start_prices.get(asset, end_price) if isinstance(start_prices, dict) else end_price
        change = calculate_daily_change(start_price, end_price)
        arrow = "📈" if change > 0 else "📉" if change < 0 else "➖"
        price_report_lines.append(f"{arrow} {asset}: ${end_price} ({change:+.2f}%)")

    # News
    positive_top, negative_top = extract_top_news()

    # Build Telegram message
    message = (
        f"<b>📊 Daily Report for {today}</b>\n\n"
        f"<b>Price Movements (24h):</b>\n" + "\n".join(price_report_lines) +
        "\n\n<b>Top Positive News:</b>\n" + "\n".join(positive_top) +
        "\n\n<b>Top Negative News:</b>\n" + "\n".join(negative_top)
    )

    send_alert(message)
    print("Daily report sent:\n", message)

if __name__ == "__main__":
    create_daily_report()

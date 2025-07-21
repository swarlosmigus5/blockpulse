# block_pulse/scheduler/daily_report.py
from datetime import datetime
from block_pulse.core.alerts import send_alert
from block_pulse.core.fetch_prices import fetch_prices

def create_daily_report():
    today = datetime.now().strftime("%Y-%m-%d")
    final_prices = fetch_prices()

    # Parse today's log entries
    news_summary = {"Positive": {}, "Negative": {}}
    positive_news = []
    negative_news = []

    with open("alerts.log", "r", encoding="utf-8") as log:
        lines = log.readlines()
        for i, line in enumerate(lines):
            if today in line:
                if "Positive:" in line or "Negative:" in line:
                    # Collect counts per asset
                    continue
                if "🟢" in line:
                    positive_news.append(line.strip())
                elif "🔴" in line:
                    negative_news.append(line.strip())

    # Take top 3 positive & negative
    positive_top = positive_news[:3]
    negative_top = negative_news[:3]

    # Build message
    message = "<b>📊 Daily Report for {}</b>\n\n".format(today)
    message += "Final Prices:\n"
    for asset, price in final_prices.items():
        message += f" - {asset}: ${price}\n"
    message += "\n<b>Top Positive News:</b>\n" + "\n".join(positive_top or ["None"])
    message += "\n\n<b>Top Negative News:</b>\n" + "\n".join(negative_top or ["None"])

    send_alert(message)

if __name__ == "__main__":
    create_daily_report()
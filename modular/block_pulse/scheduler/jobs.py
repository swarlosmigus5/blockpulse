from block_pulse.core.fetch_prices import fetch_prices
from block_pulse.core.fetch_news import fetch_crypto_news
from block_pulse.core.sentiment import analyze_text
from block_pulse.core.alerts import send_report
from block_pulse.config import KEYWORDS, PRICE_CHANGE_THRESHOLD, DAILY_PRICES_FILE, LAST_PRICES_FILE, ALERTS_LOG_FILE

import os
import json
from datetime import datetime

def load_last_prices():
    if os.path.exists(LAST_PRICES_FILE):
        with open(LAST_PRICES_FILE, "r") as f:
            return json.load(f)
    return {}

def save_last_prices(prices):
    with open(LAST_PRICES_FILE, "w") as f:
        json.dump(prices, f)

def check_price_alerts_dynamic(current_prices):
    last_prices = load_last_prices()
    alerts = []

    for asset, current_price in current_prices.items():
        if isinstance(current_price, (float, int)):
            last_price = last_prices.get(asset)
            if last_price:
                change = ((current_price - last_price) / last_price) * 100
                if abs(change) >= PRICE_CHANGE_THRESHOLD:
                    icon = "📈🟢" if change > 0 else "📉🔴"
                    alerts.append(f'{icon} <b>{asset}</b> moved {change:+.2f}%! Now: <b>${current_price}</b>')
                else:
                    # NEW: still add it, with neutral emoji ⚪
                    alerts.append(f'⚪ <b>{asset}</b>: No significant change (±{change:.2f}%). Current: <b>${current_price}</b>')
            else:
                # First time asset appears, just log the current price
                alerts.append(f'⚪ <b>{asset}</b>: No history — current price is <b>${current_price}</b>.')

            last_prices[asset] = current_price  # update history

    save_last_prices(last_prices)
    return alerts

def save_daily_start_prices(prices):
    today = datetime.now().strftime("%Y-%m-%d")
    data = {"date": today, "prices": prices}
    with open(DAILY_PRICES_FILE, "w") as f:
        json.dump(data, f)

def load_daily_start_prices():
    if os.path.exists(DAILY_PRICES_FILE):
        with open(DAILY_PRICES_FILE) as f:
            data = json.load(f)
        if data.get("date") == datetime.now().strftime("%Y-%m-%d"):
            return data.get("prices")
    return None

def run_hourly_job():
    prices = fetch_prices()
    price_alerts = check_price_alerts_dynamic(prices)

    start_prices = load_daily_start_prices()
    if not start_prices:
        save_daily_start_prices(prices)

    news = fetch_crypto_news(limit=10)
    high_impact_news = []
    sentiment_summary = {"Positive": {}, "Negative": {}}

    for article in news:
        headline = article["title"]
        link = article["link"]
        analysis = analyze_text(headline)
        sentiment = analysis["sentiment"]

        if sentiment == "Neutral":
            continue

        asset = "General"
        for key in ["BTC", "ETH", "ADA", "GOLD", "SILVER", "OIL", "COPPER"]:
            if key.lower() in headline.lower():
                asset = key
                break

        sentiment_summary[sentiment].setdefault(asset, 0)
        sentiment_summary[sentiment][asset] += 1

        if not any(kw.lower() in headline.lower() for kw in KEYWORDS):
            continue
        if sentiment == "Positive" and analysis['compound'] < 0.15:
            continue
        if sentiment == "Negative" and analysis['compound'] > -0.1:
            continue

        emoji = "🟢" if sentiment == "Positive" else "🔴"
        news_line = (
            f"{emoji} <b>{headline}</b>\n"
            f"    <i>Sentiment:</i> <b>{sentiment}</b> "
            f"(Pos: {analysis['pos']:.2f}, Neu: {analysis['neu']:.2f}, Neg: {analysis['neg']:.2f}, Score: {analysis['compound']:.2f})\n"
            f"    <a href='{link}'>Read Article</a>"
        )
        high_impact_news.append(news_line)

    def format_sentiment_line(label, data):
        return f"{label}: " + (", ".join([f"{asset} ({count})" for asset, count in data.items()]) if data else "None")

    summary_lines = [
        format_sentiment_line("🟢 Positive", sentiment_summary["Positive"]),
        format_sentiment_line("🔴 Negative", sentiment_summary["Negative"])
    ]

    message_parts = []
    if price_alerts:
        message_parts.append("📊 <b>Price Movement:</b>\n" + "\n".join(price_alerts))
    if high_impact_news:
        message_parts.append("📰 <b>High-Impact News:</b>\n" + "\n".join(high_impact_news))

    if not message_parts:
        print("No important updates this hour.")
        return

    full_message = "\n\n".join(message_parts) + "\n\n" + "\n".join(summary_lines)
    send_report("Hourly Market Report", full_message)

    log_lines = [
        f"\n--- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---",
        f"Prices: {prices}",
        "Price Alerts:" + ("\n  " + "\n  ".join(price_alerts) if price_alerts else " None")
    ]

    if high_impact_news:
        for n in high_impact_news:
            sentiment_tag = "NEWS_POSITIVE:" if "🟢" in n else "NEWS_NEGATIVE:"
            lines = n.splitlines()
            if lines:
                log_lines.append(f"{sentiment_tag} {lines[0]}")  # log only the headline line

    log_lines.append("Sentiment Summary:")
    log_lines.extend([f"  {line}" for line in summary_lines])

    with open(ALERTS_LOG_FILE, "a", encoding="utf-8") as log_file:
        log_file.write("\n".join(log_lines) + "\n")

    print("Telegram message prepared:\n", full_message)

if __name__ == '__main__':
    run_hourly_job()

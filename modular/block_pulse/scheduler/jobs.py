# news_alert_tool/scheduler/jobs.py
from block_pulse.core.fetch_prices import fetch_prices
from block_pulse.core.fetch_news import fetch_crypto_news
from block_pulse.core.sentiment import analyze_text
from block_pulse.core.alerts import send_alert
import os
import json
from datetime import datetime

KEYWORDS = [
    # Regulations & bans
    "ban", "regulation", "lawsuit", "illegal", "restriction", "crackdown", "prohibit",
    "SEC", "CFTC", "FBI", "DOJ", "legal action", "investigation", "compliance",
    
    # Positive events
    "approval", "approved", "license", "partnership", "collaboration", "launch", 
    "ETF", "IPO", "innovation", "expansion", "milestone", "all-time high",
    "integration", "upgrade", "adoption", "accepts", "mainstream",

    # Negative events
    "hack", "hacked", "breach", "exploit", "vulnerability", "theft", "scam", "fraud", "exit scam",
    "collapse", "crash", "plunge", "lawsuit", "sanction",

    # Financial impact
    "investment", "funding", "backed", "raise", "billion", "million",
    "whale", "accumulation", "dump", "sell-off", "bullish", "bearish",
    
    # Market signals
    "upgrade", "fork", "airdrop", "halving", "burn", "supply", "demand",
    "volatility", "surge", "drop", "record"
]

PRICE_CHANGE_THRESHOLD = 0.0001  # % change for alert

def load_last_prices():
    if os.path.exists("last_prices.json"):
        with open("last_prices.json", "r") as f:
            return json.load(f)
    return {}

def save_last_prices(prices):
    with open("last_prices.json", "w") as f:
        json.dump(prices, f)

def check_price_alerts_dynamic(current_prices):
    last_prices = load_last_prices()
    alerts = []

    for asset, current_price in current_prices.items():
        if isinstance(current_price, (float, int)):
            last_price = last_prices.get(asset)
            if last_price:
                change = ((current_price - last_price) / last_price) * 100

                # Determine icon and color emoji
                if change > 0:
                    icon = "📈🟢"
                elif change < 0:
                    icon = "📉🔴"
                else:
                    icon = "➖"

                alerts.append(
                    f'{icon} <b>{asset}</b> moved {change:+.2f}%! Now: <b>${current_price}</b>'
                )
            last_prices[asset] = current_price

    save_last_prices(last_prices)
    return alerts

def escape_markdown(text: str) -> str:
    # Escape special characters for MarkdownV2
    special_chars = r"_*[]()~`>#+-=|{}.!<>"
    for ch in special_chars:
        text = text.replace(ch, f"\\{ch}")
    return text
DAILY_PRICES_FILE = "daily_prices.json"

def save_daily_start_prices(prices):
    today = datetime.now().strftime("%Y-%m-%d")
    data = {"date": today, "prices": prices}
    with open(DAILY_PRICES_FILE, "w") as f:
        json.dump(data, f)

def load_daily_start_prices():
    if os.path.exists(DAILY_PRICES_FILE):
        with open(DAILY_PRICES_FILE) as f:
            data = json.load(f)
        if data["date"] == datetime.now().strftime("%Y-%m-%d"):
            return data["prices"]
    return None

def run_hourly_job():
    prices = fetch_prices()
    price_alerts = check_price_alerts_dynamic(prices)

    # Save daily start prices if it's the first run today
    start_prices = load_daily_start_prices()

    # Save new start prices if:
    # - no file exists OR
    # - file exists but is from a previous date
    if not start_prices:
        save_daily_start_prices(prices)
        start_prices = prices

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

        # Determine asset
        asset = "General"
        for key in ["BTC", "ETH", "ADA", "GOLD", "SILVER", "OIL", "COPPER"]:
            if key.lower() in headline.lower():
                asset = key
                break

        sentiment_summary[sentiment].setdefault(asset, 0)
        sentiment_summary[sentiment][asset] += 1

        # Check high impact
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

    # Format summary
    def format_sentiment_line(label, data):
        return f"{label}: " + (", ".join([f"{asset} ({count})" for asset, count in data.items()]) if data else "None")

    summary_lines = [
        format_sentiment_line("🟢 Positive", sentiment_summary["Positive"]),
        format_sentiment_line("🔴 Negative", sentiment_summary["Negative"])
    ]

    # Telegram message
    message_parts = []
    if price_alerts:
        message_parts.append("📊 <b>Price Movement:</b>\n" + "\n".join(price_alerts))
    if high_impact_news:
        message_parts.append("📰 <b>High-Impact News:</b>\n" + "\n".join(high_impact_news))
    if not (price_alerts or high_impact_news):
        message_parts.append("ℹ️ <b>No high-impact news or significant price movements this hour.</b>")

    summary_text = "\n".join(summary_lines)
    full_message = "\n\n".join(message_parts) + "\n\n" + summary_text

    send_alert(full_message)

    # Logging
    log_lines = [
    f"\n--- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---",
    f"Prices: {prices}",
    "Price Alerts:" + ("\n  " + "\n  ".join(price_alerts) if price_alerts else " None"),
]

    # Log each high-impact news item
    if high_impact_news:
        for n in high_impact_news:
            if "🟢" in n:
                log_lines.append(f"NEWS_POSITIVE: {n}")
            elif "🔴" in n:
                log_lines.append(f"NEWS_NEGATIVE: {n}")

    log_lines.extend([
        "Sentiment Summary:",
        *[f"  {line}" for line in summary_lines]
    ])

    with open("alerts.log", "a", encoding="utf-8") as log_file:
        log_file.write("\n".join(log_lines) + "\n")
    print("Telegram message prepared:\n", full_message)
    return prices

if __name__ == '__main__':
    run_hourly_job()
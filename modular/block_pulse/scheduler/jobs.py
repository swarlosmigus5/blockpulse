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
        if isinstance(current_price, (float, int)):  # Skip "Error"
            last_price = last_prices.get(asset)
            if last_price:
                change = ((current_price - last_price) / last_price) * 100
                if abs(change) >= PRICE_CHANGE_THRESHOLD:
                    direction = "↑" if change > 0 else "↓"
                    alerts.append(f"{direction} *{asset} moved {change:.2f}%!* Now: *${current_price}*")
            last_prices[asset] = current_price

    save_last_prices(last_prices)
    return alerts

def escape_markdown(text: str) -> str:
    # Escape special characters for MarkdownV2
    special_chars = r"_*[]()~`>#+-=|{}.!<>"
    for ch in special_chars:
        text = text.replace(ch, f"\\{ch}")
    return text

def run_hourly_job():
    prices = fetch_prices()
    news = fetch_crypto_news(limit=10)

    # Price alerts
    price_alerts = check_price_alerts_dynamic(prices)

    # News filtering
    filtered_news = []
    neutral_news = []
    sentiment_summary = {"Positive": {}, "Negative": {}}  # Only P/N tracked

    for headline in news:
        analysis = analyze_text(headline)
        sentiment = analysis["sentiment"]

        # Track neutral separately
        if sentiment == "Neutral":
            neutral_news.append(
                f"🔵 {headline} (Pos: {analysis['pos']:.2f}, Neu: {analysis['neu']:.2f}, Neg: {analysis['neg']:.2f}, Score: {analysis['compound']:.2f})"
            )
            continue

        # Determine asset (BTC, ETH, etc.)
        asset = "General"
        for key in ["BTC", "ETH", "ADA", "GOLD", "SILVER", "OIL", "COPPER"]:
            if key.lower() in headline.lower():
                asset = key
                break

        sentiment_summary[sentiment].setdefault(asset, 0)
        sentiment_summary[sentiment][asset] += 1

        # Check keyword relevance and sentiment strength
        if not any(kw.lower() in headline.lower() for kw in KEYWORDS):
            continue
        if abs(analysis['compound']) < 0.3:
            continue

        emoji = "🟢" if sentiment == "Positive" else "🔴"
        filtered_news.append(
            f"{emoji} <b>{headline}</b>\n"
            f"    <i>Sentiment:</i> <b>{sentiment}</b> "
            f"(Pos: {analysis['pos']:.2f}, Neu: {analysis['neu']:.2f}, Neg: {analysis['neg']:.2f}, Score: {analysis['compound']:.2f})"
        )

    # Helper for sentiment lines
    def format_sentiment_line(label, data):
        if not data:
            return f"{label}: None"
        return f"{label}: " + ", ".join([f"{asset} ({count})" for asset, count in data.items()])

    summary_lines = [
        format_sentiment_line("🟢 Positive", sentiment_summary["Positive"]),
        format_sentiment_line("🔴 Negative", sentiment_summary["Negative"])
    ]

    # Construct Telegram message
    message_parts = []
    if price_alerts:
        message_parts.append("📊 <b>Price Movement:</b>\n" + "\n".join(price_alerts))
    if filtered_news:
        message_parts.append("📰 <b>High-Impact News:</b>\n" + "\n".join(filtered_news))
    if not message_parts:
        message_parts.append("ℹ️ <b>No high-impact positive or negative news this hour.</b>")

    summary_text = "\n".join(summary_lines)
    full_message = "\n\n".join(message_parts) + "\n\n" + summary_text

    # Send Telegram alert
    send_alert(full_message)

    # Log everything (including neutrals)
    log_lines = [
        f"\n--- {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ---",
        f"Prices: {prices}",
        "Price Alerts:" + ("\n  " + "\n  ".join(price_alerts) if price_alerts else " None"),
        "High-Impact News:" + ("\n  " + "\n  ".join(filtered_news) if filtered_news else " None"),
        "Neutral Headlines:" + ("\n  " + "\n  ".join(neutral_news) if neutral_news else " None"),
        "Sentiment Summary:"
    ]
    log_lines.extend([f"  {line}" for line in summary_lines])

    with open("alerts.log", "a", encoding="utf-8") as log_file:
        log_file.write("\n".join(log_lines) + "\n")

    print("Telegram message prepared:\n", full_message)
    return prices

if __name__ == '__main__':
    run_hourly_job()
# news_alert_tool/scheduler/jobs.py
from news_alert_tool.core.fetch_prices import fetch_prices
from news_alert_tool.core.fetch_news import fetch_crypto_news
from news_alert_tool.core.sentiment import analyze_text
from news_alert_tool.core.alerts import send_alert

def run_hourly_job():
    prices = fetch_prices()
    news = fetch_crypto_news(limit=5)
    alerts = []

    # Analyze news headlines
    for headline in news:
        score = analyze_text(headline)
        if score['compound'] < -0.4:
            alerts.append(f"⚠ Negative News: {headline}")

    # Send alert if negative news found
    if alerts:
        send_alert("\n".join(alerts))

    print(f"Prices: {prices}")
    return prices

if __name__ == '__main__':
    run_hourly_job()

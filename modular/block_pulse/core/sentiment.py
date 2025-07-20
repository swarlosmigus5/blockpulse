# block_pulse/scheduler/jobs.py
from block_pulse.core.fetch_prices import fetch_prices
from block_pulse.core.fetch_news import fetch_crypto_news
from block_pulse.core.sentiment import analyze_text
from block_pulse.core.alerts import send_alert

def run_hourly_job():
    prices = fetch_prices()
    news = fetch_crypto_news(limit=5)

    alerts = []
    for headline in news:
        analysis = analyze_text(headline)
        sentiment_tag = f"[{analysis['sentiment']}]"
        alerts.append(f"{sentiment_tag} {headline}")

    # Send alert if there is any news
    if alerts:
        message = "Latest Crypto News:\n" + "\n".join(alerts)
        send_alert(message)

    print("Prices:", prices)
    print("News & Sentiment:")
    for line in alerts:
        print(" -", line)

    return prices

if __name__ == '__main__':
    run_hourly_job()

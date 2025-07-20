# news_alert_tool/core/fetch_news.py
import feedparser

def fetch_crypto_news(limit=5):
    rss_url = 'https://www.coindesk.com/arc/outboundfeeds/rss/'
    feed = feedparser.parse(rss_url)
    return [entry.title for entry in feed.entries[:limit]]

if __name__ == '__main__':
    print(fetch_crypto_news())

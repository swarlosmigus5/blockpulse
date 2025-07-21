# news_alert_tool/core/fetch_news.py
import feedparser

def fetch_crypto_news(limit=5):
    feeds = [
        'https://www.coindesk.com/arc/outboundfeeds/rss/',
        'https://www.cryptopolitan.com/feed/',
        'https://cointelegraph.com/rss'
    ]

    headlines = []
    for rss_url in feeds:
        try:
            feed = feedparser.parse(rss_url, request_headers={'User-Agent': 'Mozilla/5.0'})
            for entry in feed.entries:
                if entry.title not in headlines:
                    headlines.append(entry.title)
        except Exception as e:
            print(f"Error fetching {rss_url}: {e}")

    return headlines[:limit]

if __name__ == '__main__':
    print(fetch_crypto_news())
import feedparser

def fetch_crypto_news(limit=5):
    feeds = [
        'https://www.coindesk.com/arc/outboundfeeds/rss/',
        'https://www.cryptopolitan.com/feed/',
        'https://cointelegraph.com/rss'
    ]

    headlines = []
    seen_titles = set()

    for rss_url in feeds:
        try:
            feed = feedparser.parse(rss_url, request_headers={'User-Agent': 'Mozilla/5.0'})
            for entry in feed.entries:
                title = entry.get("title", "").strip()
                link = entry.get("link", "").strip()

                if title and title not in seen_titles:
                    seen_titles.add(title)
                    headlines.append({
                        "title": title,
                        "link": link
                    })
        except Exception as e:
            print(f"Error fetching {rss_url}: {e}")

    return headlines[:limit]

if __name__ == '__main__':
    # Test printing of news
    for news in fetch_crypto_news():
        print(f"{news['title']} - {news['link']}")
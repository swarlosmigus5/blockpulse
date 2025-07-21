# news_alert_tool/core/fetch_prices.py
import requests

def fetch_prices():
    urls = {
        'BTC': 'https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd',
        'ETH': 'https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd',
        'ADA': 'https://api.coingecko.com/api/v3/simple/price?ids=cardano&vs_currencies=usd',
        'GOLD': 'https://api.coingecko.com/api/v3/simple/price?ids=gold&vs_currencies=usd',
        'SILVER': 'https://api.coingecko.com/api/v3/simple/price?ids=silver&vs_currencies=usd',
        'OIL': 'https://api.coingecko.com/api/v3/simple/price?ids=crude-oil&vs_currencies=usd'
    }

    prices = {}
    for asset, url in urls.items():
        try:
            response = requests.get(url, timeout=10)
            data = response.json()
            prices[asset] = data[list(data.keys())[0]]['usd']
        except Exception as e:
            prices[asset] = f"Error: {e}"
    return prices

if __name__ == '__main__':
    print(fetch_prices())

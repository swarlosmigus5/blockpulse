# news_alert_tool/core/fetch_prices.py
import requests
import yfinance as yf

def fetch_crypto_prices():
    """Fetch current prices for BTC, ETH, and ADA using CoinGecko API."""
    url = "https://api.coingecko.com/api/v3/simple/price"
    params = {
        "ids": "bitcoin,ethereum,cardano",
        "vs_currencies": "usd"
    }
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return {
            "BTC": data.get("bitcoin", {}).get("usd", "Error"),
            "ETH": data.get("ethereum", {}).get("usd", "Error"),
            "ADA": data.get("cardano", {}).get("usd", "Error")
        }
    except Exception as e:
        print(f"Error fetching crypto prices: {e}")
        return {"BTC": "Error", "ETH": "Error", "ADA": "Error"}

def fetch_commodity_prices():
    """Fetch current prices for Gold, Silver, Oil, and Copper using Yahoo Finance."""
    tickers = {
        "GOLD": "GC=F",
        "SILVER": "SI=F",
        "OIL": "CL=F",
        "COPPER": "HG=F"
    }

    prices = {}
    for name, symbol in tickers.items():
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d")
            if not data.empty:
                prices[name] = round(float(data["Close"].iloc[-1]), 2)
            else:
                prices[name] = "Error"
        except Exception as e:
            print(f"Error fetching {name}: {e}")
            prices[name] = "Error"

    return prices

def fetch_prices():
    """Fetch combined crypto and commodity prices."""
    prices = {}
    prices.update(fetch_crypto_prices())
    prices.update(fetch_commodity_prices())
    return prices

if __name__ == "__main__":
    print(fetch_prices())
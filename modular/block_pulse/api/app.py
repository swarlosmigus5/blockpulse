# news_alert_tool/api/app.py
from fastapi import FastAPI
from news_alert_tool.core.fetch_prices import fetch_prices
from news_alert_tool.core.fetch_news import fetch_crypto_news
from news_alert_tool.core.sentiment import analyze_text

app = FastAPI()

@app.get('/')
def root():
    return {'status': 'News Alert Tool API is running.'}

@app.get('/prices')
def get_prices():
    return fetch_prices()

@app.get('/news')
def get_news():
    return {'news': fetch_crypto_news()}

@app.get('/analyze')
def analyze_example(text: str = "Bitcoin surges on ETF news"):
    return analyze_text(text)

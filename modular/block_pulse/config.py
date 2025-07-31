# block_pulse/config.py
BOT_TOKEN = "7949258037:AAGMNc15aeG-dI8-NGWY-haeocVxAFJrYXs"   # Insert your Telegram bot token
CHAT_ID = "5639662445"     # Insert your Telegram chat ID

# Thresholds
PRICE_CHANGE_THRESHOLD = 1.0  # 1% for "significant" movement

# Keywords for News Impact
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

# File Storage
DAILY_PRICES_FILE = "/data/daily_prices.json"
LAST_PRICES_FILE = "/data/last_prices.json"
ALERTS_LOG_FILE = "/data/alerts.log"

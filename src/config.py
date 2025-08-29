from datetime import timedelta

# Hashtags/queries to target - removed # symbols for better compatibility
HASHTAGS = ["sensex", "banknifty", "nifty50", "intraday", "stockmarket", "trading"]

# Enhanced scraping settings
COLLECT_WINDOW_HOURS = 24
MIN_TWEETS = 2000

# Output locations
RAW_OUT = "data/raw_tweets.jsonl"
CLEAN_PARQUET = "data/clean_tweets.parquet"
PLOTS_DIR = "data/plots"
BACKUP_DATA_DIR = "data/backups"

# Enhanced batching & backoff for better reliability
SCRAPE_BATCH = 200        # Smaller batches to avoid rate limits
SLEEP_MIN_SEC = 2.0       # Increased minimum sleep
SLEEP_MAX_SEC = 5.0       # Increased maximum sleep
MAX_RETRIES = 5           # Maximum retries per hashtag
EXPONENTIAL_BACKOFF = True # Use exponential backoff

# Alternative data sources configuration
ENABLE_FALLBACK_NEWS = True
ENABLE_PLACEHOLDER_DATA = True  # Generate synthetic data if all else fails

# News API configuration (for fallbacks)
NEWS_API_SOURCES = [
    "economic-times",
    "business-standard", 
    "moneycontrol",
    "bloomberg",
    "reuters"
]

# Processing
CONTENT_HASH_COL = "content_hash"
TIMESTAMP_COL = "timestamp"
TEXT_COL = "content"
TEXT_CLEAN_COL = "content_clean"

# Analysis
TFIDF_MAX_FEATURES = 5000
MIN_DF = 3
NGRAM_RANGE = (1, 2)

# Bootstrap CI
BOOTSTRAP_SAMPLES = 500
BOOTSTRAP_ALPHA = 0.05

# Plotting
MAX_POINTS_FOR_PLOT = 35000

# Market data fallback - synthetic market indicators
SYNTHETIC_MARKET_KEYWORDS = [
    "bullish trend", "bearish sentiment", "market volatility",
    "index movement", "trading volume", "support levels",
    "resistance levels", "breakout pattern", "market correction",
    "sector rotation", "institutional buying", "retail sentiment"
]

# Rate limiting protection
USER_AGENT_ROTATION = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36", 
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36"
]

# Error handling
LOG_LEVEL = "INFO"
SAVE_FAILED_REQUESTS = True
MAX_CONSECUTIVE_FAILURES = 10
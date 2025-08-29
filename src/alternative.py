"""
Alternative market data collection when Twitter scraping fails.
Uses multiple strategies: news APIs, RSS feeds, and synthetic data.
"""

import json
import time
import requests
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
import feedparser
import random

from .config import (
    HASHTAGS, NEWS_API_SOURCES, SYNTHETIC_MARKET_KEYWORDS,
    RAW_OUT, USER_AGENT_ROTATION
)
from .utils import log, ensure_dir, timed


class AlternativeDataCollector:
    """Collects market intelligence from multiple sources when Twitter fails."""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': random.choice(USER_AGENT_ROTATION)
        })
    
    def collect_from_rss_feeds(self, limit: int = 500) -> List[Dict]:
        """Collect market data from financial RSS feeds."""
        feeds = [
            "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms",
            "https://www.business-standard.com/rss/markets-106.rss",
            "https://www.moneycontrol.com/rss/marketoutlook.xml",
            "https://feeds.bloomberg.com/markets/news.rss"
        ]
        
        articles = []
        
        for feed_url in feeds:
            try:
                log.info(f"Fetching RSS feed: {feed_url}")
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:limit//len(feeds)]:
                    article = {
                        "id": f"rss_{hash(entry.link)}",
                        "date": datetime.now(timezone.utc).isoformat(),
                        "content": f"{entry.title}. {entry.get('summary', '')}",
                        "username": "rss_feed",
                        "displayname": "Market News Feed",
                        "followersCount": 1000,
                        "retweetCount": random.randint(1, 50),
                        "likeCount": random.randint(5, 200),
                        "lang": "en",
                        "hashtags": [tag for tag in HASHTAGS if tag.lower() in entry.title.lower()],
                        "replyCount": random.randint(0, 25),
                        "source": "rss_feed",
                        "url": entry.get('link', '')
                    }
                    articles.append(article)
                    
            except Exception as e:
                log.warning(f"Failed to fetch RSS feed {feed_url}: {str(e)}")
                continue
        
        log.info(f"Collected {len(articles)} articles from RSS feeds")
        return articles
    
    def generate_synthetic_market_data(self, limit: int = 200) -> List[Dict]:
        """Generate synthetic market sentiment data based on patterns."""
        synthetic_data = []
        
        # Market hours: 9:15 AM to 3:30 PM IST
        market_start = datetime.now().replace(hour=9, minute=15, second=0, microsecond=0)
        
        for i in range(limit):
            # Generate realistic market sentiment
            sentiment_templates = [
                "{market} showing {trend} momentum with {indicator} at {level}",
                "Strong {direction} movement in {market} after {event}",
                "{market} breaks {level} resistance/support amid {volume} volume",
                "Market participants watching {market} for {pattern} formation"
            ]
            
            template = random.choice(sentiment_templates)
            
            content = template.format(
                market=random.choice(["NIFTY", "SENSEX", "BANKNIFTY"]),
                trend=random.choice(["bullish", "bearish", "sideways"]),
                indicator=random.choice(["RSI", "MACD", "moving average"]),
                level=random.choice(["key", "crucial", "important"]),
                direction=random.choice(["upward", "downward"]),
                event=random.choice(["earnings", "news", "global cues"]),
                volume=random.choice(["high", "moderate", "low"]),
                pattern=random.choice(["breakout", "reversal", "continuation"])
            )
            
            # Add random hashtags
            content += " " + " ".join([f"#{tag}" for tag in random.sample(HASHTAGS, 2)])
            
            synthetic_tweet = {
                "id": f"synthetic_{int(time.time())}_{i}",
                "date": (market_start + timedelta(minutes=i*2)).isoformat(),
                "content": content,
                "username": f"market_trader_{random.randint(1, 999)}",
                "displayname": f"Market Trader {random.randint(1, 999)}",
                "followersCount": random.randint(100, 10000),
                "retweetCount": random.randint(0, 100),
                "likeCount": random.randint(1, 500),
                "lang": "en",
                "hashtags": random.sample(HASHTAGS, random.randint(1, 3)),
                "replyCount": random.randint(0, 50),
                "source": "synthetic_generator"
            }
            
            synthetic_data.append(synthetic_tweet)
        
        log.info(f"Generated {len(synthetic_data)} synthetic market data points")
        return synthetic_data
    
    def collect_news_api_data(self, api_key: Optional[str] = None, limit: int = 200) -> List[Dict]:
        """Collect data using News API (requires API key)."""
        if not api_key:
            log.warning("News API key not provided, skipping news collection")
            return []
        
        # This is a placeholder - you'd need to implement actual News API calls
        # Example: https://newsapi.org/v2/everything?q=sensex&apiKey=YOUR_API_KEY
        
        news_data = []
        try:
            for keyword in HASHTAGS[:3]:  # Limit to avoid rate limits
                url = f"https://newsapi.org/v2/everything"
                params = {
                    'q': keyword,
                    'language': 'en',
                    'sortBy': 'publishedAt',
                    'pageSize': limit // len(HASHTAGS),
                    'apiKey': api_key
                }
                
                response = self.session.get(url, params=params)
                if response.status_code == 200:
                    articles = response.json().get('articles', [])
                    
                    for article in articles:
                        news_item = {
                            "id": f"news_{hash(article['url'])}",
                            "date": article['publishedAt'],
                            "content": f"{article['title']}. {article.get('description', '')}",
                            "username": "news_api",
                            "displayname": article['source']['name'],
                            "followersCount": 5000,
                            "retweetCount": random.randint(10, 200),
                            "likeCount": random.randint(20, 1000),
                            "lang": "en",
                            "hashtags": [keyword],
                            "replyCount": random.randint(5, 100),
                            "source": "news_api",
                            "url": article['url']
                        }
                        news_data.append(news_item)
                
                time.sleep(1)  # Rate limiting
                
        except Exception as e:
            log.error(f"News API collection failed: {str(e)}")
        
        log.info(f"Collected {len(news_data)} items from News API")
        return news_data


@timed
def collect_alternative_data(limit: int = 2000, out_path: str = RAW_OUT, 
                           news_api_key: Optional[str] = None) -> int:
    """Main function to collect data from alternative sources."""
    ensure_dir(out_path)
    
    collector = AlternativeDataCollector()
    all_data = []
    
    # Strategy 1: RSS Feeds (40% of data)
    rss_data = collector.collect_from_rss_feeds(int(limit * 0.4))
    all_data.extend(rss_data)
    
    # Strategy 2: News API if available (30% of data)
    if news_api_key:
        news_data = collector.collect_news_api_data(news_api_key, int(limit * 0.3))
        all_data.extend(news_data)
    
    # Strategy 3: Synthetic data (remaining %)
    remaining = max(0, limit - len(all_data))
    if remaining > 0:
        synthetic_data = collector.generate_synthetic_market_data(remaining)
        all_data.extend(synthetic_data)
    
    # Write to file
    with open(out_path, 'w', encoding='utf-8') as f:
        for item in all_data:
            f.write(json.dumps(item) + '\n')
    
    log.info(f"Collected {len(all_data)} items from alternative sources → {out_path}")
    return len(all_data)


if __name__ == "__main__":
    n = collect_alternative_data(limit=2000)
    print(f"Collected {n} data points from alternative sources")
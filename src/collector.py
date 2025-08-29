# src/collector.py

import os
import json
from datetime import datetime, timedelta
import random
import time
from typing import List

import snscrape.modules.twitter as sntwitter


# ---------- Simple logger ----------
def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")


# ---------- Helpers ----------
def jitter_sleep(min_sec=2, max_sec=5):
    """Sleep with jitter to avoid rate-limits."""
    delay = random.uniform(min_sec, max_sec)
    log(f"Sleeping for {delay:.2f}s")
    time.sleep(delay)


def ensure_dir(path: str):
    os.makedirs(os.path.dirname(path), exist_ok=True)


# ---------- Core scraper ----------
def _build_hashtag_iter(tags: List[str], hours: int):
    since = (datetime.utcnow() - timedelta(hours=hours)).strftime("%Y-%m-%d")
    until = datetime.utcnow().strftime("%Y-%m-%d")

    for tag in tags:
        query = f"#{tag} since:{since} until:{until}"
        log(f"Building scraper for query: {query}")
        scraper = sntwitter.TwitterSearchScraper(query)
        for tweet in scraper.get_items():
            yield tweet


def collect_tweets(tags: List[str], hours: int, limit: int, out_path: str, append=False):
    ensure_dir(out_path)
    mode = "a" if append else "w"

    count = 0
    with open(out_path, mode, encoding="utf-8") as f:
        for tweet in _build_hashtag_iter(tags, hours):
            record = {
                "id": tweet.id,
                "date": tweet.date.isoformat(),
                "content": tweet.content,
                "username": tweet.user.username,
                "url": tweet.url,
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            count += 1

            if count % 100 == 0:
                log(f"Collected {count} tweets...")

            if limit and count >= limit:
                break

            jitter_sleep(0.5, 1.5)

    log(f"✅ Done! Collected {count} tweets into {out_path}")
    return count


# ---------- Run directly ----------
if __name__ == "__main__":
    hashtags = ["AI", "Python", "OpenAI"]   # change as needed
    collect_tweets(
        tags=hashtags,
        hours=24,
        limit=500,
        out_path="data/raw/tweets.jsonl",
        append=False
    )

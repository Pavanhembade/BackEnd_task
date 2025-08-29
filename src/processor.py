import json
from typing import Iterable, Dict, Any
import pandas as pd
from tqdm import tqdm

from .config import RAW_OUT, CLEAN_PARQUET, CONTENT_HASH_COL, TEXT_COL, TEXT_CLEAN_COL, TIMESTAMP_COL
from .utils import log, clean_text, sha1_hash, ensure_dir, timed

def read_jsonl(path: str) -> Iterable[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except Exception as e:
                log.warning(f"Bad JSON line skipped: {e}")

def process(input_path: str = RAW_OUT, output_path: str = CLEAN_PARQUET) -> int:
    ensure_dir("data")

    rows = []
    with timed("load & clean"):
        for rec in tqdm(read_jsonl(input_path), desc="Cleaning"):
            txt = rec.get(TEXT_COL, "") or ""
            txt_clean = clean_text(txt)
            chash = sha1_hash(txt_clean or txt or "")
            rows.append({
                "id": rec.get("id"),
                "username": rec.get("username"),
                "displayname": rec.get("displayname"),
                TIMESTAMP_COL: rec.get("timestamp"),
                "likes": rec.get("like_count", 0),
                "retweets": rec.get("retweet_count", 0),
                "replies": rec.get("reply_count", 0),
                "quotes": rec.get("quote_count", 0),
                "lang": rec.get("lang"),
                "hashtags": rec.get("hashtags"),
                "mentions": rec.get("mentioned_users"),
                TEXT_COL: rec.get(TEXT_COL, ""),
                TEXT_CLEAN_COL: txt_clean,
                CONTENT_HASH_COL: chash,
            })

    with timed("to DataFrame"):
        df = pd.DataFrame(rows)
        # Parse ISO timestamps reliably
        df[TIMESTAMP_COL] = pd.to_datetime(df[TIMESTAMP_COL], errors="coerce", utc=True)

    with timed("deduplicate"):
        before = len(df)
        df = df.drop_duplicates(subset=[CONTENT_HASH_COL])
        after = len(df)
        log.info(f"Deduplicated: {before - after} duplicates removed (kept {after})")

    with timed("to parquet"):
        df.to_parquet(output_path, index=False)
        log.info(f"Saved cleaned data → {output_path}")

    return len(df)

if __name__ == "__main__":
    process()

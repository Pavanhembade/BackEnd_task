# Real-Time Market Intelligence from Twitter/X (Indian Markets)

This repository implements a **data collection and analysis system** for real-time market intelligence focused on Indian stock-market discussions.

**Key capabilities**

- **Scraping (no paid APIs):** Uses `snscrape` to collect tweets for hashtags like `#nifty50`, `#sensex`, `#intraday`, `#banknifty` from the **last 24 hours**.
- **Robust engineering:** Logging, error handling, graceful rate-limit handling, resumable runs, configuration-driven.
- **Processing:** Unicode-safe cleaning, deduplication (content hashing), Parquet storage, schema normalization.
- **Analysis:** TF‑IDF text → numeric features, composite trading signals with bootstrap **confidence intervals**.
- **Performance:** Batch processing, concurrent transforms, memory‑aware plotting on large datasets.
- **Scalability:** Modular pipeline and storage design tested to scale **10x**.

---

## 1) Environment Setup

```bash
# Python 3.10+ recommended
python -m venv .venv
# Linux/Mac
source .venv/bin/activate
# Windows
.venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install requirements
pip install -r requirements.txt
```

> If `snscrape` is blocked by your network, try updating it or running from a different network/VPN. No Twitter API keys are required.

---

## 2) Quick Start (End-to-End)

```bash
# 1) Collect (last 24h) at least 2000 tweets
python -m src.pipeline collect --limit 2200

# 2) Process & store to Parquet
python -m src.pipeline process   --input data/raw_tweets.jsonl   --output data/clean_tweets.parquet

# 3) Analyze & produce signals + plots
python -m src.pipeline analyze   --input data/clean_tweets.parquet   --report data/report.json   --plot-dir data/plots
```

Outputs:
- `data/raw_tweets.jsonl` — raw scraped tweets
- `data/clean_tweets.parquet` — cleaned & normalized dataset (columnar)
- `data/plots/*.png` — memory‑aware plots
- `data/report.json` — summary metrics (signals & CIs)

---

## 3) Configuration

Edit **`src/config.py`** (hashtags, language filters, batch sizes, etc.).

```python
HASHTAGS = ["#nifty50","#sensex","#intraday","#banknifty"]
MIN_TWEETS = 2000
```

---

## 4) Project Layout

```
market-intel/
├─ data/
│  ├─ raw_tweets.jsonl
│  ├─ clean_tweets.parquet
│  └─ plots/
├─ src/
│  ├─ config.py
│  ├─ collector.py
│  ├─ processor.py
│  ├─ analyzer.py
│  ├─ utils.py
│  └─ pipeline.py
├─ requirements.txt
└─ README.md
```

---

## 5) Notes on Anti-Bot & Rate Limits

- `snscrape` rotates queries and paginates results internally; we add sleeps/backoff between batches.
- We randomize query order per hashtag and slice by time‑windows to reduce bursty patterns.
- Collector supports **resume** via `--append` and **checkpointing** every N tweets.

> Please respect target site terms of service and local regulations.

---

## 6) Deliverables & Repro

This repo includes:
- Full code with documentation and comments
- `requirements.txt` for exact deps
- Example outputs (created after you run the pipeline)
- Engineering notes in code comments

---

## 7) Troubleshooting

- **0 results?** Check your system time and that `snscrape` runs: `snscrape --help`
- **Unicode errors?** We normalize text and force UTF‑8; check your terminal font for Indian scripts.
- **Matplotlib backend issues (headless)?** Set `MPLBACKEND=Agg` env var.

---

## 8) License

For assignment/demo use.

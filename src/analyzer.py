import os, json, math, random
from typing import Tuple, Dict
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # headless
import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import (
    CLEAN_PARQUET, TFIDF_MAX_FEATURES, MIN_DF, NGRAM_RANGE,
    BOOTSTRAP_SAMPLES, BOOTSTRAP_ALPHA, MAX_POINTS_FOR_PLOT,
    PLOTS_DIR, TEXT_CLEAN_COL, TIMESTAMP_COL
)
from .utils import log, ensure_dir, timed

def build_features(texts: pd.Series) -> Tuple[TfidfVectorizer, np.ndarray]:
    vec = TfidfVectorizer(
        max_features=TFIDF_MAX_FEATURES,
        min_df=MIN_DF,
        ngram_range=NGRAM_RANGE,
        strip_accents=None,
        lowercase=True
    )
    X = vec.fit_transform(texts.fillna(""))
    return vec, X

def composite_signal(X, likes, retweets, replies) -> np.ndarray:
    # Simple composite:
    #   signal_i = tfidf_norm_i * (1 + log1p(engagement_i))
    # where engagement_i = w1*likes + w2*retweets + w3*replies
    # Normalize TF-IDF row‑wise by L2 norm proxy (sum of squares)
    tfidf_strength = np.sqrt((X.power(2)).sum(axis=1)).A1  # vector norm proxy
    engagement = 0.6*np.log1p(likes) + 1.0*np.log1p(retweets) + 0.3*np.log1p(replies)
    signal = tfidf_strength * (1.0 + engagement)
    return signal

def bootstrap_ci(values: np.ndarray, alpha=BOOTSTRAP_ALPHA, n=BOOTSTRAP_SAMPLES) -> Tuple[float, float]:
    rng = np.random.default_rng(42)
    if len(values) == 0:
        return (math.nan, math.nan)
    means = []
    for _ in range(n):
        sample = rng.choice(values, size=len(values), replace=True)
        means.append(np.mean(sample))
    low = np.quantile(means, alpha/2)
    high = np.quantile(means, 1 - alpha/2)
    return (float(low), float(high))

def memory_aware_lineplot(series: pd.Series, title: str, path: str):
    ensure_dir(os.path.dirname(path))
    # Downsample if very long
    s = series.dropna()
    if len(s) > MAX_POINTS_FOR_PLOT:
        s = s.sample(MAX_POINTS_FOR_PLOT, random_state=42).sort_index()
    plt.figure(figsize=(10, 4.5))
    s.plot()
    plt.title(title)
    plt.xlabel("Time")
    plt.ylabel("Signal")
    plt.tight_layout()
    plt.savefig(path, dpi=120)
    plt.close()

def analyze(input_path: str = CLEAN_PARQUET, report_path: str = "data/report.json", plot_dir: str = PLOTS_DIR) -> Dict:
    ensure_dir(plot_dir)

    with timed("load parquet"):
        df = pd.read_parquet(input_path)

    with timed("build features"):
        vec, X = build_features(df[TEXT_CLEAN_COL])

    with timed("composite signals"):
        signal = composite_signal(
            X,
            df["likes"].fillna(0).to_numpy(),
            df["retweets"].fillna(0).to_numpy(),
            df["replies"].fillna(0).to_numpy(),
        )
        df["signal"] = signal

    with timed("aggregate signals"):
        # Hourly aggregation
        df["hour"] = df[TIMESTAMP_COL].dt.floor("H")
        hourly = df.groupby("hour")["signal"].mean().sort_index()

    with timed("bootstrap CI"):
        mean_signal = float(np.mean(signal)) if len(signal) else float("nan")
        ci_low, ci_high = bootstrap_ci(signal)

    with timed("plots"):
        memory_aware_lineplot(hourly, "Hourly Composite Signal", os.path.join(plot_dir, "hourly_signal.png"))

    # Save report
    report = {
        "n_rows": int(len(df)),
        "mean_signal": mean_signal,
        "mean_signal_ci": [ci_low, ci_high],
        "time_range": [
            str(df[TIMESTAMP_COL].min()) if len(df) else None,
            str(df[TIMESTAMP_COL].max()) if len(df) else None,
        ],
        "top_terms": [t for t, _ in sorted(vec.vocabulary_.items(), key=lambda x: x[1])[:25]],
        "plots": {
            "hourly_signal": os.path.join(plot_dir, "hourly_signal.png")
        }
    }
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    log.info(f"Report saved → {report_path}")

    # Overwrite parquet with signal column for downstream
    df.to_parquet(input_path, index=False)

    return report

if __name__ == "__main__":
    analyze()

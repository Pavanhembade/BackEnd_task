import functools
import logging, os, sys, time, random, re, unicodedata, hashlib
from contextlib import contextmanager
from functools import wraps

# ---------- Logging ----------
def setup_logging(name: str = "market_intel", level=logging.INFO):
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    handler = logging.StreamHandler(sys.stdout)
    fmt = logging.Formatter("[%(asctime)s] %(levelname)s %(name)s - %(message)s")
    handler.setFormatter(fmt)
    logger.addHandler(handler)
    return logger

log = setup_logging()

# ---------- Sleep/backoff helpers ----------
def jitter_sleep(min_sec: float, max_sec: float):
    time.sleep(random.uniform(min_sec, max_sec))


def timed(func):
    """Decorator to measure execution time of a function"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)   # original function runs here
        end = time.time()
        print(f"[timed] {func.__name__} took {end - start:.2f}s")
        return result
    return wrapper


# ---------- Text utilities ----------
_url_pat = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
_mention_pat = re.compile(r"@\w+")
_hashtag_hash = re.compile(r"#")
_ws_multi = re.compile(r"\s+")

def normalize_unicode(txt: str) -> str:
    return unicodedata.normalize("NFKC", txt)

def strip_urls(txt: str) -> str:
    return _url_pat.sub("", txt)

def strip_mentions(txt: str) -> str:
    return _mention_pat.sub("", txt)

def strip_hash_symbol(txt: str) -> str:
    return _hashtag_hash.sub("", txt)

def collapse_spaces(txt: str) -> str:
    return _ws_multi.sub(" ", txt).strip()

def clean_text(txt: str) -> str:
    if not isinstance(txt, str):
        return ""
    txt = normalize_unicode(txt)
    txt = strip_urls(txt)
    txt = strip_mentions(txt)
    txt = strip_hash_symbol(txt)
    txt = collapse_spaces(txt)
    return txt

def sha1_hash(txt: str) -> str:
    return hashlib.sha1((txt or "").encode("utf-8", errors="ignore")).hexdigest()

# ---------- Files ----------
import os

def ensure_dir(path: str):
    """Ensure the parent directory exists for a file or folder path."""
    dir_path = path if os.path.isdir(path) or path.endswith(os.sep) else os.path.dirname(path)
    if dir_path:  # avoid trying to make '' (current dir)
        os.makedirs(dir_path, exist_ok=True)

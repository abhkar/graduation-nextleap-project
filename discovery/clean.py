"""Merge per-source files into one cleaned corpus.

Steps (each one is counted, so the funnel can go in the evidence log):
  1. drop empty text
  2. redact phone numbers / emails that people paste into reviews
  3. drop exact & near-exact duplicates (same normalised text)
  4. drop items older than the recency window (undated items are kept)
  5. flag low-information items ("good app", "nice") - kept but excluded
     from theme shares, because they carry no reason
"""
from __future__ import annotations

import hashlib
import re
from collections import Counter

from .store import ITEMS, RAW_DIR, read_jsonl, write_jsonl

PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
WORD_RE = re.compile(r"[a-zA-Zऀ-ॿ']+")
GENERIC = {"good", "nice", "great", "best", "excellent", "awesome", "bad", "worst", "ok", "okay",
           "app", "service", "very", "super", "amazing", "useless", "poor", "experience", "the", "is", "a"}


def redact(text: str) -> str:
    return EMAIL_RE.sub("[email]", PHONE_RE.sub("[phone]", text))


def _norm(text: str) -> str:
    return " ".join(w.lower() for w in WORD_RE.findall(text))


def is_low_info(text: str) -> bool:
    words = WORD_RE.findall(text.lower())
    if len(words) < 6:
        return True
    return len(set(words) - GENERIC) < 3


def build_corpus(since: str | None = "2024-01-01") -> dict:
    funnel = Counter()
    seen: set[str] = set()
    out = []
    for path in sorted(RAW_DIR.glob("source_*.jsonl")):
        for it in read_jsonl(path):
            funnel[f"collected:{it['source']}"] += 1
            if not it.get("text"):
                funnel["drop:empty"] += 1
                continue
            it["text"] = redact(it["text"])
            key = hashlib.md5(_norm(it["text"]).encode()).hexdigest()
            if key in seen:
                funnel["drop:duplicate"] += 1
                continue
            seen.add(key)
            if since and it.get("date") and it["date"] < since:
                funnel["drop:too_old"] += 1
                continue
            it["low_info"] = is_low_info(it["text"])
            funnel["kept_low_info" if it["low_info"] else "kept_informative"] += 1
            out.append(it)
    write_jsonl(ITEMS, out)
    return dict(funnel)

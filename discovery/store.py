"""Common item format + JSONL storage.

Every source is normalised to one dict shape:

    id          stable id: "<source>:<native id>"
    source      play_store | app_store | reddit | trustpilot | youtube | investor | manual
    text        review / post / comment body (title folded in)
    rating      1-5 star rating if the source has one, else None
    date        ISO date (YYYY-MM-DD) or None
    author_hash short salted hash of the author name - never the name itself
    url         permalink where available
    meta        source-specific extras (thumbs-up count, subreddit, app version ...)

Raw collected data lives in research/raw/ (gitignored). Only aggregated
outputs and the anonymised golden set are written to research/discovery/.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# DISCOVERY_DATA_DIR lets tests run against a throwaway folder.
_DATA = Path(os.environ["DISCOVERY_DATA_DIR"]) if os.environ.get("DISCOVERY_DATA_DIR") else ROOT / "research"
RAW_DIR = _DATA / "raw"
OUT_DIR = _DATA / "discovery"

ITEMS = RAW_DIR / "items.jsonl"            # cleaned, merged corpus
CLASSIFIED = RAW_DIR / "classified.jsonl"  # corpus + labels

_SALT = os.environ.get("DISCOVERY_SALT", "nl-uc-discovery")


def author_hash(name: str | None) -> str | None:
    if not name:
        return None
    return hashlib.sha256((_SALT + name.strip().lower()).encode()).hexdigest()[:10]


def make_item(source: str, native_id: str, text: str, *, rating=None, date=None,
              author=None, url=None, **meta) -> dict:
    return {
        "id": f"{source}:{native_id}",
        "source": source,
        "text": (text or "").strip(),
        "rating": rating,
        "date": date,
        "author_hash": author_hash(author),
        "url": url,
        "meta": meta,
    }


def write_jsonl(path: Path, rows) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    n = 0
    with path.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            n += 1
    return n


def read_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def source_file(source: str) -> Path:
    return RAW_DIR / f"source_{source}.jsonl"

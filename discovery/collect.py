"""Collectors for public Urban Company feedback.

Each collector returns a list of items (see store.make_item) and the CLI writes
them to research/raw/source_<name>.jsonl. Collectors are independent: one
failing (blocked, rate-limited, layout changed) never stops the others.

Sources
  play_store  Google Play reviews, sampled *per star rating* (stratified) so
              1-star rants don't crowd out everything else; the app's real
              rating histogram is saved for re-weighting later.
  app_store   Apple App Store public RSS review feed (max ~500 most recent).
  reddit      Posts + comments mentioning Urban Company / UrbanClap.
  trustpilot  Public review pages (best effort - layout can change).
  manual      Anything pasted into a CSV: YouTube comments, investor-letter
              excerpts, survey free text. Columns: text[,source,date,rating,url]
"""
from __future__ import annotations

import csv
import json
import re
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

from .store import RAW_DIR, make_item

UA = "Mozilla/5.0 (research script; customer-feedback theme analysis)"
PLAY_APP_ID = "com.urbanclap.urbanclap"
APP_STORE_SEARCH_TERM = "urban company"
REDDIT_QUERIES = ['"urban company"', "urbanclap", '"urban clap"']
TRUSTPILOT_DOMAIN = "urbancompany.com"
MENTION_RE = re.compile(r"urban\s*company|urban\s*clap|\buc\b", re.I)


def _get(url: str, **kw) -> requests.Response:
    headers = {"User-Agent": UA, **kw.pop("headers", {})}
    for attempt in range(4):
        r = requests.get(url, headers=headers, timeout=30, **kw)
        if r.status_code == 429:
            time.sleep(5 * (attempt + 1))
            continue
        r.raise_for_status()
        return r
    r.raise_for_status()
    return r


# --------------------------------------------------------------------- Play
def play_store(per_star: int = 200, country: str = "in") -> list[dict]:
    from google_play_scraper import Sort, app, reviews

    info = app(PLAY_APP_ID, lang="en", country=country)
    # Population rating histogram -> used by bias.py for post-stratification.
    (RAW_DIR / "play_store_histogram.json").write_text(json.dumps({
        "histogram": info.get("histogram"), "score": info.get("score"),
        "ratings": info.get("ratings"), "installs": info.get("installs"),
        "fetched": datetime.now(timezone.utc).isoformat(),
    }, indent=2))

    items = []
    for star in range(1, 6):
        got, token = [], None
        while len(got) < per_star:
            batch, token = reviews(PLAY_APP_ID, lang="en", country=country,
                                   sort=Sort.NEWEST, count=min(200, per_star - len(got)),
                                   filter_score_with=star, continuation_token=token)
            if not batch:
                break
            got.extend(batch)
            if token is None:
                break
        for r in got:
            items.append(make_item(
                "play_store", r["reviewId"], r.get("content") or "",
                rating=r.get("score"), date=r["at"].date().isoformat() if r.get("at") else None,
                author=r.get("userName"),
                thumbs_up=r.get("thumbsUpCount"), app_version=r.get("reviewCreatedVersion"),
                company_replied=bool(r.get("replyContent")), sampled_star=star,
            ))
    return items


# ---------------------------------------------------------------- App Store
def _find_app_store_id(country: str) -> str:
    r = _get("https://itunes.apple.com/search",
             params={"term": APP_STORE_SEARCH_TERM, "country": country, "entity": "software", "limit": 5})
    for res in r.json().get("results", []):
        if "urban" in res.get("trackName", "").lower():
            return str(res["trackId"])
    raise RuntimeError("Urban Company app not found in App Store search")


def app_store(country: str = "in", pages: int = 10) -> list[dict]:
    app_id = _find_app_store_id(country)
    items = []
    for page in range(1, pages + 1):
        url = f"https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
        entries = _get(url).json().get("feed", {}).get("entry", [])
        if isinstance(entries, dict):
            entries = [entries]
        entries = [e for e in entries if "im:rating" in e]  # first entry can be app metadata
        if not entries:
            break
        for e in entries:
            title = e.get("title", {}).get("label", "")
            body = e.get("content", {}).get("label", "")
            items.append(make_item(
                "app_store", e["id"]["label"], f"{title}. {body}" if title else body,
                rating=int(e["im:rating"]["label"]),
                date=e.get("updated", {}).get("label", "")[:10] or None,
                author=e.get("author", {}).get("name", {}).get("label"),
                app_version=e.get("im:version", {}).get("label"), app_id=app_id,
            ))
        time.sleep(1)
    return items


# ------------------------------------------------------------------- Reddit
def reddit(max_posts: int = 300, comments_for_top: int = 60) -> list[dict]:
    posts: dict[str, dict] = {}
    for q in REDDIT_QUERIES:
        after = None
        while len(posts) < max_posts:
            r = _get("https://www.reddit.com/search.json",
                     params={"q": q, "sort": "relevance", "t": "all", "limit": 100, "after": after})
            data = r.json()["data"]
            for c in data["children"]:
                p = c["data"]
                posts.setdefault(p["id"], p)
            after = data.get("after")
            if not after:
                break
            time.sleep(2)

    items = []
    for p in posts.values():
        text = f"{p.get('title', '')}. {p.get('selftext', '')}".strip(". ")
        if not MENTION_RE.search(text):
            continue
        items.append(make_item(
            "reddit", f"t3_{p['id']}", text,
            date=datetime.fromtimestamp(p["created_utc"], timezone.utc).date().isoformat(),
            author=p.get("author"), url="https://www.reddit.com" + p["permalink"],
            subreddit=p.get("subreddit"), score=p.get("score"), num_comments=p.get("num_comments"),
            kind="post",
        ))

    # Comments carry most of the "why I stopped / kept using it" detail.
    top = sorted(posts.values(), key=lambda p: p.get("num_comments", 0), reverse=True)[:comments_for_top]
    for p in top:
        try:
            thread = _get("https://www.reddit.com" + p["permalink"] + ".json", params={"limit": 500}).json()
        except requests.RequestException:
            continue
        stack = list(thread[1]["data"]["children"]) if len(thread) > 1 else []
        while stack:
            c = stack.pop()
            if c.get("kind") != "t1":
                continue
            d = c["data"]
            body = d.get("body", "")
            if body and body not in ("[deleted]", "[removed]") and len(body) > 40:
                items.append(make_item(
                    "reddit", f"t1_{d['id']}", body,
                    date=datetime.fromtimestamp(d["created_utc"], timezone.utc).date().isoformat(),
                    author=d.get("author"), url="https://www.reddit.com" + d.get("permalink", ""),
                    subreddit=d.get("subreddit"), score=d.get("score"), kind="comment",
                    thread_title=p.get("title"),
                ))
            replies = d.get("replies")
            if isinstance(replies, dict):
                stack.extend(replies["data"]["children"])
        time.sleep(2)
    return items


# --------------------------------------------------------------- Trustpilot
def trustpilot(pages: int = 20) -> list[dict]:
    items = []
    for page in range(1, pages + 1):
        html = _get(f"https://www.trustpilot.com/review/{TRUSTPILOT_DOMAIN}", params={"page": page}).text
        m = re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>', html, re.S)
        if not m:
            break
        reviews = json.loads(m.group(1)).get("props", {}).get("pageProps", {}).get("reviews", [])
        if not reviews:
            break
        for rv in reviews:
            title, body = rv.get("title") or "", rv.get("text") or ""
            items.append(make_item(
                "trustpilot", rv["id"], f"{title}. {body}" if title else body,
                rating=rv.get("rating"),
                date=(rv.get("dates", {}).get("publishedDate") or "")[:10] or None,
                author=(rv.get("consumer") or {}).get("displayName"),
                url=f"https://www.trustpilot.com/reviews/{rv['id']}",
                country=(rv.get("consumer") or {}).get("countryCode"),
            ))
        time.sleep(2)
    return items


# ------------------------------------------------------------------- Manual
def manual(path: str | Path, default_source: str = "manual") -> list[dict]:
    """Import a CSV you assembled by hand (YouTube comments, investor letters...).

    Required column: text. Optional: source, date (YYYY-MM-DD), rating, url, id.
    """
    items = []
    with open(path, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f)):
            if not (row.get("text") or "").strip():
                continue
            src = (row.get("source") or default_source).strip()
            items.append(make_item(
                src, row.get("id") or f"{Path(path).stem}-{i}", row["text"],
                rating=int(row["rating"]) if (row.get("rating") or "").strip().isdigit() else None,
                date=(row.get("date") or "").strip() or None, url=(row.get("url") or "").strip() or None,
            ))
    return items


COLLECTORS = {
    "play_store": play_store,
    "app_store": app_store,
    "reddit": reddit,
    "trustpilot": trustpilot,
}

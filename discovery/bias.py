"""Bias correction for public feedback.

Public reviews are not a random sample of customers. We correct for what we can
measure and explicitly flag what we can't.

Corrected (numbers change):
  1. Star-rating skew. We sample Play reviews *equally per star* (so we have
     enough of each), then re-weight every review by
         w(star) = population_share(star) / sample_share(star)
     using the app's real rating histogram. Unhappy reviewers are heavily
     over-represented in the raw review stream; this puts them back to their
     true proportion.
  2. Source volume. One source (usually Play) can dominate by sheer count.
     After step 1, each source is scaled so all sources carry equal total
     weight - Reddit's long, reasoned posts count as much as Play's volume.
  3. No-reason items. Low-information ("nice app") and OTHER items are
     excluded from the *reason* shares (reported separately).

Flagged (can't be corrected from this data - must be checked in interviews/survey):
  - Silent churn: people who just forget UC rarely write a review, so
    NO_TRIGGER_FORGOT / LOW_NEED_FREQUENCY will be under-counted.
  - Reviewer profile: app reviewers + Redditors skew urban, young, vocal.
  - Recency/incident spikes: a bad week can flood reviews.

Uncertainty: 95% bootstrap intervals on every weighted share.
"""
from __future__ import annotations

import json
import random
from collections import defaultdict

from .store import RAW_DIR
from .taxonomy import THEME_IDS


def star_weights(items: list[dict]) -> dict[int, float]:
    """Post-stratification weights for Play Store items, by star."""
    path = RAW_DIR / "play_store_histogram.json"
    if not path.exists():
        return {}
    hist = json.loads(path.read_text()).get("histogram") or []
    if len(hist) != 5 or not sum(hist):
        return {}
    pop = {s + 1: c / sum(hist) for s, c in enumerate(hist)}
    sample = defaultdict(int)
    for it in items:
        if it["source"] == "play_store" and it.get("rating"):
            sample[it["rating"]] += 1
    n = sum(sample.values())
    return {s: pop[s] / (sample[s] / n) for s in sample if sample[s]}


def attach_weights(items: list[dict]) -> dict:
    """Adds w_raw, w_star, w_final to each item. Returns weight diagnostics."""
    sw = star_weights(items)
    for it in items:
        it["w_raw"] = 1.0
        it["w_star"] = sw.get(it.get("rating"), 1.0) if it["source"] == "play_store" and sw else 1.0
    by_src = defaultdict(float)
    for it in items:
        by_src[it["source"]] += it["w_star"]
    k = len(by_src) or 1
    total = sum(by_src.values())
    for it in items:
        it["w_final"] = it["w_star"] * (total / k) / by_src[it["source"]]
    return {"star_weights": sw, "source_weight_totals_before_balancing": dict(by_src)}


BARRIERS_ONLY = ("OTHER", "POSITIVE_HABIT")


def theme_shares(items: list[dict], weight: str, theme_key=lambda it: it["label"]["primary_theme"],
                 exclude=("OTHER",), n_boot: int = 500, seed: int = 7) -> dict[str, dict]:
    """Weighted share of each primary theme among items with a reason, + bootstrap CI."""
    pool = [it for it in items if theme_key(it) not in exclude]
    if not pool:
        return {}

    def shares(sample):
        tot = sum(it[weight] for it in sample) or 1
        acc = defaultdict(float)
        for it in sample:
            acc[theme_key(it)] += it[weight]
        return {t: acc[t] / tot for t in THEME_IDS if t not in exclude}

    point = shares(pool)
    rng = random.Random(seed)
    boots = defaultdict(list)
    for _ in range(n_boot):
        s = shares([rng.choice(pool) for _ in pool])
        for t, v in s.items():
            boots[t].append(v)
    out = {}
    for t, v in point.items():
        b = sorted(boots[t])
        out[t] = {"share": v, "lo": b[int(0.025 * n_boot)], "hi": b[int(0.975 * n_boot) - 1], "n": sum(1 for it in pool if theme_key(it) == t)}
    return out

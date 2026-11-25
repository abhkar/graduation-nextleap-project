"""Keyword baseline classifier.

Deliberately simple. It exists so that (a) the pipeline runs end-to-end without
an API key and (b) the evidence log can show how much the LLM adds over naive
keyword matching on the same golden set.
"""
from __future__ import annotations

import re

from .taxonomy import THEMES

WONT = re.compile(r"never (?:use|book|again)|won'?t (?:use|book)|not (?:using|booking) again|uninstall|deleted (?:the )?app|last time|switch(?:ed|ing) to", re.I)
WILL = re.compile(r"will (?:definitely )?(?:use|book) again|book(?:ing)? again|highly recommend|keep using", re.I)
REPEAT = re.compile(r"every (?:month|time|week)|regular(?:ly)? use|been using .* (?:years|months)|always (?:use|book)|many times|\d+(?:th|rd|nd)? time", re.I)

CATEGORY_KW = {
    "salon_women": ["wax", "facial", "threading", "pedicure", "manicure", "salon for women", "beautician"],
    "salon_men": ["haircut", "beard", "salon for men", "shave"],
    "spa_massage": ["massage", "spa"],
    "cleaning": ["cleaning", "bathroom", "kitchen clean", "sofa", "deep clean"],
    "pest_control": ["pest", "cockroach", "termite"],
    "ac_appliance_repair": ["ac ", "a.c", "air condition", "washing machine", "fridge", "refrigerator", "microwave", "geyser"],
    "electrician_plumber_carpenter": ["electrician", "plumber", "carpenter", "tap", "leak", "wiring", "fan"],
    "painting": ["paint"],
    "water_purifier": ["ro ", "purifier", "native"],
    "smart_locks_products": ["lock"],
}


def classify_one(text: str) -> dict:
    t = " " + text.lower() + " "
    scores = {tid: sum(t.count(k) for k in th["keywords"]) for tid, th in THEMES.items()}
    ranked = sorted((s, tid) for tid, s in scores.items() if s > 0)[::-1]
    primary = ranked[0][1] if ranked else "OTHER"
    secondary = [tid for s, tid in ranked[1:3]]

    if WONT.search(text):
        signal = "WONT_RETURN"
    elif REPEAT.search(text):
        signal = "REPEAT_USER"
    elif WILL.search(text):
        signal = "WILL_RETURN"
    else:
        signal = "UNCLEAR"

    cat = next((c for c, kws in CATEGORY_KW.items() if any(k in t for k in kws)), "unknown")
    return {"primary_theme": primary, "secondary_themes": secondary,
            "rebook_signal": signal, "service_category": cat}


def classify(items: list[dict]) -> list[dict]:
    for it in items:
        it["rules"] = classify_one(it["text"])
    return items

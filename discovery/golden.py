"""Golden set: hand-label ~20 items, measure how often the AI agrees.

Blind by design: golden_set.csv shows only the text, never the AI's label, so
the human labeller isn't anchored. The AI/rule labels for the same ids are kept
in research/raw/golden_key.json and only joined at scoring time.

Workflow
  1. python -m discovery golden          -> research/discovery/golden_set.csv
  2. open it (Excel / Google Sheets), fill human_primary_theme and
     human_rebook_signal using research/discovery/codebook.md, save as CSV
  3. python -m discovery agree           -> agreement %, Cohen's kappa, and
     research/discovery/golden_disagreements.md (your "AI corrected" cases)
"""
from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict

from .store import OUT_DIR, RAW_DIR
from .taxonomy import REBOOK_SIGNALS, THEME_IDS

GOLDEN_CSV = OUT_DIR / "golden_set.csv"
GOLDEN_KEY = RAW_DIR / "golden_key.json"
DISAGREE_MD = OUT_DIR / "golden_disagreements.md"


def build(items: list[dict], n: int = 20, seed: int = 42) -> int:
    """Stratified sample: spread across AI themes and sources, informative items only."""
    pool = [it for it in items if not it.get("low_info") and it.get("label")]
    rng = random.Random(seed)
    by_theme = defaultdict(list)
    for it in pool:
        by_theme[it["label"]["primary_theme"]].append(it)
    for v in by_theme.values():
        rng.shuffle(v)
    picked, seen_src = [], Counter()
    # round-robin over themes, preferring sources we have fewer of
    while len(picked) < min(n, len(pool)):
        progressed = False
        for t in sorted(by_theme):
            if len(picked) >= n or not by_theme[t]:
                continue
            by_theme[t].sort(key=lambda it: seen_src[it["source"]])
            it = by_theme[t].pop(0)
            picked.append(it)
            seen_src[it["source"]] += 1
            progressed = True
        if not progressed:
            break
    rng.shuffle(picked)

    GOLDEN_CSV.parent.mkdir(parents=True, exist_ok=True)
    with GOLDEN_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["golden_id", "source", "rating", "text",
                    "human_primary_theme", "human_rebook_signal", "notes"])
        for i, it in enumerate(picked, 1):
            w.writerow([f"G{i:02d}", it["source"], it.get("rating") or "", it["text"], "", "", ""])
    GOLDEN_KEY.write_text(json.dumps({
        f"G{i:02d}": {"id": it["id"], "ai": it["label"], "rules": it.get("rules")}
        for i, it in enumerate(picked, 1)
    }, indent=2, ensure_ascii=False))
    return len(picked)


def _kappa(pairs: list[tuple[str, str]]) -> float | None:
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def score() -> dict:
    key = json.loads(GOLDEN_KEY.read_text())
    rows = list(csv.DictReader(GOLDEN_CSV.open(encoding="utf-8")))
    rows = [r for r in rows if (r.get("human_primary_theme") or "").strip()]
    bad = [r["golden_id"] for r in rows
           if r["human_primary_theme"].strip() not in THEME_IDS
           or (r["human_rebook_signal"].strip() and r["human_rebook_signal"].strip() not in REBOOK_SIGNALS)]
    if bad:
        raise SystemExit(f"Unknown label codes in rows {bad}; use the ids in codebook.md")

    theme_ai, theme_rules, sig_ai, any_ai = [], [], [], 0
    disagreements = []
    for r in rows:
        k = key[r["golden_id"]]
        h_theme = r["human_primary_theme"].strip()
        ai = k["ai"]
        theme_ai.append((h_theme, ai["primary_theme"]))
        if k.get("rules"):
            theme_rules.append((h_theme, k["rules"]["primary_theme"]))
        if r["human_rebook_signal"].strip():
            sig_ai.append((r["human_rebook_signal"].strip(), ai["rebook_signal"]))
        if h_theme == ai["primary_theme"] or h_theme in ai.get("secondary_themes", []):
            any_ai += 1
        if h_theme != ai["primary_theme"]:
            disagreements.append((r, ai))

    n = len(rows)
    res = {
        "n_labelled": n,
        "primary_theme_agreement_ai": sum(a == b for a, b in theme_ai) / n if n else None,
        "primary_theme_kappa_ai": _kappa(theme_ai),
        "human_theme_in_ai_primary_or_secondary": any_ai / n if n else None,
        "primary_theme_agreement_rules_baseline": (sum(a == b for a, b in theme_rules) / len(theme_rules)) if theme_rules else None,
        "primary_theme_kappa_rules_baseline": _kappa(theme_rules),
        "rebook_signal_agreement_ai": (sum(a == b for a, b in sig_ai) / len(sig_ai)) if sig_ai else None,
        "n_disagreements": len(disagreements),
    }

    lines = ["# Golden set - AI vs human disagreements", "",
             "Fill in **Verdict** for each: `AI wrong` (human label kept; counts as an AI rejection/correction "
             "for the evidence log), `Human wrong` (AI caught something), or `Ambiguous` (codebook needs a clearer rule).", ""]
    for r, ai in disagreements:
        lines += [f"## {r['golden_id']} ({r['source']}, rating {r['rating'] or '-'})", "",
                  f"> {r['text'][:600]}", "",
                  f"- Human: **{r['human_primary_theme']}** / {r['human_rebook_signal'] or '-'}",
                  f"- AI: **{ai['primary_theme']}** (secondary: {', '.join(ai.get('secondary_themes') or []) or '-'}) / "
                  f"{ai['rebook_signal']}, confidence {ai.get('confidence', '-')}",
                  f"- AI evidence: \"{ai.get('evidence', '')}\"",
                  f"- Human note: {r.get('notes') or '-'}",
                  "- Verdict: _TBD_", ""]
    DISAGREE_MD.write_text("\n".join(lines), encoding="utf-8")
    (OUT_DIR / "golden_agreement.json").write_text(json.dumps(res, indent=2))
    return res

"""Write research/discovery/report.md + theme_shares.csv from labelled items."""
from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import date

from . import bias
from .store import OUT_DIR
from .taxonomy import THEMES, codebook_text


def _pct(x):
    return "-" if x is None else f"{100 * x:.0f}%"


def write_codebook():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lines = ["# Codebook", "", "Used identically by Claude, the keyword baseline and the human golden-set labeller.", "",
             "| Theme id | Meaning | Solvable from customer side? |", "|---|---|---|"]
    for tid, t in THEMES.items():
        lines.append(f"| `{tid}` | {t['definition']} | {'yes' if t['in_scope'] else 'no (pricing / pro management are out of scope)'} |")
    lines += ["", "```", codebook_text(), "```", ""]
    (OUT_DIR / "codebook.md").write_text("\n".join(lines), encoding="utf-8")


def build(items: list[dict], funnel: dict | None) -> str:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    write_codebook()
    labelled = [it for it in items if it.get("label") and not it.get("low_info")]
    diag = bias.attach_weights(labelled)

    raw = bias.theme_shares(labelled, "w_raw", exclude=bias.BARRIERS_ONLY)
    star = bias.theme_shares(labelled, "w_star", exclude=bias.BARRIERS_ONLY)
    final = bias.theme_shares(labelled, "w_final", exclude=bias.BARRIERS_ONLY)
    churn = bias.theme_shares([it for it in labelled if it["label"]["rebook_signal"] == "WONT_RETURN"], "w_final",
                              exclude=bias.BARRIERS_ONLY)
    loyal = [it for it in labelled if it["label"]["rebook_signal"] in ("REPEAT_USER", "WILL_RETURN")]
    loyal_shares = bias.theme_shares(loyal, "w_final")

    rank_raw = {t: i for i, (t, _) in enumerate(sorted(raw.items(), key=lambda kv: -kv[1]["share"]), 1)}
    order = sorted(final.items(), key=lambda kv: -kv[1]["share"])

    with (OUT_DIR / "theme_shares.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["theme", "label", "in_scope", "n", "raw_share", "star_corrected_share",
                    "final_share", "final_ci_lo", "final_ci_hi", "share_among_wont_return", "share_among_repeat_or_will_return"])
        for t, v in order:
            w.writerow([t, THEMES[t]["label"], THEMES[t]["in_scope"], v["n"],
                        round(raw[t]["share"], 4), round(star[t]["share"], 4), round(v["share"], 4),
                        round(v["lo"], 4), round(v["hi"], 4),
                        round(churn.get(t, {}).get("share", 0), 4), round(loyal_shares.get(t, {}).get("share", 0), 4)])

    src_counts = Counter(it["source"] for it in labelled)
    sig_counts = Counter(it["label"]["rebook_signal"] for it in labelled)
    cat_counts = Counter(it["label"]["service_category"] for it in labelled)
    agree = [it for it in labelled if it.get("rules")]
    rules_agree = sum(it["rules"]["primary_theme"] == it["label"]["primary_theme"] for it in agree) / len(agree) if agree else None

    L = [f"# Discovery engine report - Urban Company repeat bookings", "",
         f"_Generated {date.today().isoformat()} by `python -m discovery report`. Raw data stays in `research/raw/` (gitignored)._", "",
         "## 1. Corpus", ""]
    if funnel:
        L += ["| Step | Count |", "|---|---|"] + [f"| {k} | {v} |" for k, v in sorted(funnel.items())] + [""]
    L += [f"Labelled, informative items used below: **{len(labelled)}** "
          f"({', '.join(f'{s}: {n}' for s, n in src_counts.most_common())}).", ""]

    L += ["## 2. Why customers don't come back - theme shares", "",
          "Share of items whose *main* reason is a barrier to coming back (OTHER and positive-habit items excluded). "
          "**Final** = star-rating corrected + sources balanced; bracket = 95% bootstrap interval.", "",
          "| # | Theme | Raw | Star-corrected | **Final** | Rank change vs raw | Customer-side solvable |",
          "|---|---|---|---|---|---|---|"]
    for i, (t, v) in enumerate(order, 1):
        move = rank_raw.get(t, i) - i
        arrow = f"up {move}" if move > 0 else (f"down {-move}" if move < 0 else "same")
        L.append(f"| {i} | {THEMES[t]['label']} (`{t}`) | {_pct(raw[t]['share'])} | {_pct(star[t]['share'])} | "
                 f"**{_pct(v['share'])}** ({_pct(v['lo'])}-{_pct(v['hi'])}) | {arrow} | {'yes' if THEMES[t]['in_scope'] else 'no'} |")
    L += ["", "## 3. Lenses", "",
          f"Rebook signals: {', '.join(f'{k} {n}' for k, n in sig_counts.most_common())}.", "",
          "| Theme | Among people saying they **won't return** | Among **repeat / will-return** people |", "|---|---|---|"]
    for t in [t for t, _ in order] + ["POSITIVE_HABIT"]:
        L.append(f"| {THEMES[t]['label']} | {_pct(churn.get(t, {}).get('share'))} | {_pct(loyal_shares.get(t, {}).get('share'))} |")
    L += ["", f"Service categories mentioned: {', '.join(f'{k} {n}' for k, n in cat_counts.most_common(8))}.", ""]

    L += ["## 4. What the evidence sounds like", ""]
    by_theme = defaultdict(list)
    for it in labelled:
        if it["label"].get("evidence") and it["label"].get("confidence") == "high":
            by_theme[it["label"]["primary_theme"]].append(it)
    for t in [t for t, _ in order[:8]] + ["POSITIVE_HABIT"]:
        ex = sorted(by_theme[t], key=lambda it: it.get("w_final", 0), reverse=True)[:3]
        if not ex:
            continue
        L.append(f"**{THEMES[t]['label']}**")
        for it in ex:
            link = f" ([link]({it['url']}))" if it.get("url") else ""
            L.append(f"- \"{it['label']['evidence']}\" - {it['source']}{', ' + str(it['rating']) + '*' if it.get('rating') else ''}{link}")
        L.append("")

    L += ["## 5. Bias correction - what changed and what we can't fix", "",
          f"- **Star-rating weights** (population share / sample share): "
          f"{json.dumps({k: round(v, 2) for k, v in sorted(diag['star_weights'].items())}) if diag['star_weights'] else 'not applied (no Play histogram)'}",
          f"- **Source balancing**: weight per source before balancing {json.dumps({k: round(v, 1) for k, v in diag['source_weight_totals_before_balancing'].items()})}; after balancing every source carries equal weight.",
          "- **Not correctable here - verify in survey/interviews:** silent churners who just forget UC rarely post, so "
          "`NO_TRIGGER_FORGOT` and `LOW_NEED_FREQUENCY` are likely *under*-stated; reviewers skew metro, young and vocal; "
          "incident spikes can inflate quality/support themes.", "",
          "## 6. AI vs keyword baseline", "",
          f"Keyword rules pick the same primary theme as Claude on {_pct(rules_agree)} of items. "
          "See `golden_agreement.json` for agreement with human labels.", ""]
    md = "\n".join(L)
    (OUT_DIR / "report.md").write_text(md, encoding="utf-8")
    return md

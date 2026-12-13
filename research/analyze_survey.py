"""Summarise the 90-day repeat-booking survey and check it for contradictions.

Usage:
  python research/analyze_survey.py responses.xlsx [--sheet NAME] [--label synthetic|real] [--out DIR]
  python research/analyze_survey.py responses.csv --label real

Columns are matched by keyword (see FIELDS), so a Google Forms CSV export works if the
question wording is close. Prints a markdown summary and writes survey_summary.{md,json}.
"""
import argparse, collections, csv, json, math, os, sys

FIELDS = {  # key: words that must all appear in the column header (lower-case)
    "repeat": ["repeat", "90"],
    "category": ["service category"],
    "bookings": ["total", "bookings"],
    "channel": ["discover"],
    "rating": ["experience"],
    "need": ["further", "need"],
    "reason": ["reason"],
    "provider": ["provider used"],
    "followup": ["follow-up received"],
    "expect": ["expected"],
    "tracking": ["tracking"],
    "reminders": ["reminders"],
    "consider": ["consider uc"],
    "household": ["household"],
}


def load(path, sheet):
    if path.lower().endswith(".csv"):
        with open(path, newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    ws = wb[sheet] if sheet else wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h or "") for h in next(it)]
    return [dict(zip(head, r)) for r in it if any(v not in (None, "") for v in r)]


def map_columns(head):
    cols = {}
    for key, words in FIELDS.items():
        for h in head:
            if all(w in h.lower() for w in words):
                cols[key] = h
                break
    return cols


def pct(n, d):
    return f"{n}/{d} ({round(100 * n / d)}%)" if d else "n/a"


def ci95(n, d):
    if not d:
        return None
    p = n / d
    return round(196 * math.sqrt(p * (1 - p) / d))  # +/- percentage points


def table(rows, key, cols):
    c = collections.Counter(str(r.get(cols[key]) or "(blank)") for r in rows)
    return c.most_common()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--sheet")
    ap.add_argument("--label", choices=["synthetic", "real"], required=True)
    ap.add_argument("--out", default=".")
    a = ap.parse_args()

    rows = load(a.path, a.sheet)
    cols = map_columns(list(rows[0].keys()))
    missing = [k for k in ("repeat", "rating", "need", "reason", "provider") if k not in cols]
    if missing:
        sys.exit(f"columns not found for: {missing}. Headers: {list(rows[0].keys())}")

    yes = lambda r: str(r[cols["repeat"]]).strip().lower().startswith("y")
    had_need = lambda r: str(r[cols["need"]]).strip().lower().startswith("yes")
    happy = lambda r: str(r[cols["rating"]]) in ("Excellent", "Good")
    rep = [r for r in rows if yes(r)]
    non = [r for r in rows if not yes(r)]
    n = len(rows)

    s = {"label": a.label, "n": n, "returners": len(rep), "non_returners": len(non)}
    s["repeat_rate"] = pct(len(rep), n)
    s["repeat_rate_moe_pp"] = ci95(len(rep), n)
    s["non_returners_satisfied"] = pct(sum(map(happy, non)), len(non))
    s["non_returners_with_need"] = pct(sum(map(had_need, non)), len(non))
    need_non = [r for r in non if had_need(r)]
    s["need_met_outside_uc"] = pct(
        sum(str(r[cols["provider"]]) != "Urban Company" for r in need_non), len(need_non))
    s["non_returner_reasons"] = table(non, "reason", cols)
    s["non_returner_provider"] = table(need_non, "provider", cols)
    if "category" in cols:
        cat = collections.defaultdict(lambda: [0, 0])
        for r in rows:
            cat[r[cols["category"]]][0 if yes(r) else 1] += 1
        s["repeat_by_category"] = {k: pct(v[0], sum(v)) for k, v in sorted(cat.items())}
    for k in ("tracking", "expect", "reminders", "consider"):
        if k in cols:
            s[k] = table(rows, k, cols)

    # consistency checks: answers that contradict each other inside one response
    issues = []
    for r in non:
        if "no further" in str(r[cols["reason"]]).lower() and had_need(r):
            issues.append("non-returner gives 'no further need' as reason but reports a need")
        if str(r[cols["provider"]]) == "Urban Company":
            issues.append("non-returner says the later need was met by Urban Company")
    for r in rep:
        if not had_need(r):
            issues.append("returner reports no further need")
        if str(r[cols["rating"]]) == "Poor" and "consider" in cols and "not" in str(r[cols["consider"]]).lower():
            issues.append("returner rated Poor and would not consider UC again")
    s["consistency_issues"] = collections.Counter(issues).most_common()

    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "survey_summary.json"), "w") as f:
        json.dump(s, f, indent=2, ensure_ascii=False)
    md = [f"# Survey summary ({a.label.upper()} data, n = {n})", ""]
    if a.label == "synthetic":
        md += ["> SYNTHETIC: generated records, not customers. Use only to test this analysis.", ""]
    for k, v in s.items():
        if isinstance(v, list):
            md.append(f"**{k}**")
            md += [f"- {x}: {c}" for x, c in v] or ["- none"]
        elif isinstance(v, dict):
            md.append(f"**{k}**")
            md += [f"- {x}: {c}" for x, c in v.items()]
        else:
            md.append(f"- **{k}**: {v}")
    out = "\n".join(md) + "\n"
    with open(os.path.join(a.out, "survey_summary.md"), "w") as f:
        f.write(out)
    print(out)


if __name__ == "__main__":
    main()

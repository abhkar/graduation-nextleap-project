"""Discovery engine CLI.

  python -m discovery collect [--sources play_store,app_store,reddit,trustpilot]
  python -m discovery import FILE.csv [--source youtube]   # manual sources
  python -m discovery clean [--since 2024-01-01]
  python -m discovery classify [--rules-only] [--limit N]
  python -m discovery report
  python -m discovery golden [--n 20]
  python -m discovery agree
  python -m discovery all                                  # collect->clean->classify->report->golden
"""
from __future__ import annotations

import argparse
import json
import sys

from . import clean, classify_rules, collect, golden, report
from .store import CLASSIFIED, ITEMS, OUT_DIR, RAW_DIR, read_jsonl, source_file, write_jsonl

FUNNEL = RAW_DIR / "funnel.json"


def cmd_collect(args):
    names = args.sources.split(",") if args.sources else list(collect.COLLECTORS)
    for name in names:
        print(f"[collect] {name} ...", file=sys.stderr)
        try:
            items = collect.COLLECTORS[name]()
        except Exception as e:  # one blocked source must not stop the rest
            print(f"[collect] {name} FAILED: {type(e).__name__}: {e}", file=sys.stderr)
            continue
        n = write_jsonl(source_file(name), items)
        print(f"[collect] {name}: {n} items", file=sys.stderr)


def cmd_import(args):
    items = collect.manual(args.file, default_source=args.source)
    n = write_jsonl(source_file(f"{args.source}_{__import__('pathlib').Path(args.file).stem}"), items)
    print(f"[import] {n} items from {args.file}", file=sys.stderr)


def cmd_clean(args):
    funnel = clean.build_corpus(since=args.since or None)
    FUNNEL.write_text(json.dumps(funnel, indent=2))
    print(json.dumps(funnel, indent=2))


def cmd_classify(args):
    items = classify_rules.classify(read_jsonl(ITEMS))
    if args.rules_only:
        for it in items:
            it["label"] = dict(it["rules"], confidence="low", evidence="", sentiment="neutral", model="rules")
    else:
        from . import classify_llm
        labels = classify_llm.classify(items, limit=args.limit)
        for it in items:
            if it["id"] in labels:
                it["label"] = labels[it["id"]]
    n = write_jsonl(CLASSIFIED, items)
    print(f"[classify] {sum(1 for it in items if it.get('label'))}/{n} items labelled", file=sys.stderr)


def cmd_report(args):
    funnel = json.loads(FUNNEL.read_text()) if FUNNEL.exists() else None
    report.build(read_jsonl(CLASSIFIED), funnel)
    print(f"[report] wrote {OUT_DIR / 'report.md'} and theme_shares.csv", file=sys.stderr)


def cmd_golden(args):
    n = golden.build(read_jsonl(CLASSIFIED), n=args.n)
    print(f"[golden] {n} items -> {golden.GOLDEN_CSV}", file=sys.stderr)


def cmd_agree(args):
    print(json.dumps(golden.score(), indent=2))
    print(f"[agree] disagreements -> {golden.DISAGREE_MD}", file=sys.stderr)


def main(argv=None):
    p = argparse.ArgumentParser(prog="discovery")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("collect"); s.add_argument("--sources"); s.set_defaults(f=cmd_collect)
    s = sub.add_parser("import"); s.add_argument("file"); s.add_argument("--source", default="manual"); s.set_defaults(f=cmd_import)
    s = sub.add_parser("clean"); s.add_argument("--since", default="2024-01-01"); s.set_defaults(f=cmd_clean)
    s = sub.add_parser("classify"); s.add_argument("--rules-only", action="store_true"); s.add_argument("--limit", type=int); s.set_defaults(f=cmd_classify)
    s = sub.add_parser("report"); s.set_defaults(f=cmd_report)
    s = sub.add_parser("golden"); s.add_argument("--n", type=int, default=20); s.set_defaults(f=cmd_golden)
    s = sub.add_parser("agree"); s.set_defaults(f=cmd_agree)
    s = sub.add_parser("all"); s.add_argument("--sources"); s.add_argument("--since", default="2024-01-01")
    s.add_argument("--rules-only", action="store_true"); s.add_argument("--limit", type=int); s.add_argument("--n", type=int, default=20)
    s.set_defaults(f=lambda a: [fn(a) for fn in (cmd_collect, cmd_clean, cmd_classify, cmd_report, cmd_golden)])
    args = p.parse_args(argv)
    args.f(args)


if __name__ == "__main__":
    main()

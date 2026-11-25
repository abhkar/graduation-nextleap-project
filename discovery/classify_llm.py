"""Claude-based theme tagging.

Items are sent in batches (by character budget) with the shared codebook. The
response is constrained to a JSON schema (structured outputs), so every label
is a valid theme id. Results are appended to research/raw/llm_labels.jsonl as
they arrive, so an interrupted run resumes where it stopped.

Auth: the Anthropic SDK reads ANTHROPIC_API_KEY (or an `ant auth login`
profile) from the environment. Nothing is hard-coded.
"""
from __future__ import annotations

import json
import sys

import anthropic

from .store import RAW_DIR, read_jsonl
from .taxonomy import REBOOK_SIGNALS, SERVICE_CATEGORIES, THEME_IDS, codebook_text

MODEL = "claude-opus-5-5"
LABELS_FILE = RAW_DIR / "llm_labels.jsonl"
BATCH_CHARS = 24_000
PROMPT_VERSION = "v1"

SYSTEM = f"""You are a research analyst coding public customer feedback about Urban Company (UC), an Indian at-home services app (salon, cleaning, AC/appliance repair, plumbing, pest control, etc.).

The research question: why do customers NOT make a second booking within 90 days of their first completed one - and what makes the ones who do come back?

Code each item using this codebook:

{codebook_text()}

Rules:
- Code what the author actually says, not what you guess. If no reason is given, use OTHER and UNCLEAR.
- primary_theme is the single main reason; secondary_themes holds up to 2 other clearly present themes (may be empty, never repeats the primary).
- evidence is a short verbatim span (max ~20 words) from the item that justifies the primary theme; empty string if OTHER.
- Text may be in English, Hindi or Hinglish; code it the same way.
- Return one label per item, using the item's index exactly as given."""

SCHEMA = {
    "type": "object",
    "properties": {
        "labels": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "index": {"type": "integer"},
                    "primary_theme": {"type": "string", "enum": THEME_IDS},
                    "secondary_themes": {"type": "array", "items": {"type": "string", "enum": THEME_IDS}},
                    "rebook_signal": {"type": "string", "enum": list(REBOOK_SIGNALS)},
                    "service_category": {"type": "string", "enum": SERVICE_CATEGORIES},
                    "sentiment": {"type": "string", "enum": ["negative", "mixed", "neutral", "positive"]},
                    "confidence": {"type": "string", "enum": ["low", "medium", "high"]},
                    "evidence": {"type": "string"},
                },
                "required": ["index", "primary_theme", "secondary_themes", "rebook_signal",
                             "service_category", "sentiment", "confidence", "evidence"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["labels"],
    "additionalProperties": False,
}


def _batches(items: list[dict]):
    batch, size = [], 0
    for it in items:
        n = len(it["text"])
        if batch and size + n > BATCH_CHARS:
            yield batch
            batch, size = [], 0
        batch.append(it)
        size += n
    if batch:
        yield batch


def _label_batch(client: anthropic.Anthropic, batch: list[dict]) -> dict[str, dict]:
    body = "\n\n".join(
        f"<item index=\"{i}\" source=\"{it['source']}\" rating=\"{it.get('rating') or ''}\">\n{it['text']}\n</item>"
        for i, it in enumerate(batch)
    )
    resp = client.beta.messages.create(
        model=MODEL,
        max_tokens=16000,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Code these {len(batch)} items:\n\n{body}"}],
        output_config={"effort": "low", "format": {"type": "json_schema", "schema": SCHEMA}},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if resp.stop_reason == "refusal":
        print(f"  batch refused ({resp.stop_details}); items left unlabelled", file=sys.stderr)
        return {}
    if resp.stop_reason == "max_tokens":
        print("  batch hit max_tokens; items left unlabelled (will retry next run)", file=sys.stderr)
        return {}
    text = next(b.text for b in resp.content if b.type == "text")
    out = {}
    for lab in json.loads(text)["labels"]:
        i = lab.pop("index")
        if 0 <= i < len(batch):
            lab["secondary_themes"] = [t for t in lab["secondary_themes"] if t != lab["primary_theme"]][:2]
            lab["model"] = resp.model
            lab["prompt_version"] = PROMPT_VERSION
            out[batch[i]["id"]] = lab
    return out


def classify(items: list[dict], limit: int | None = None) -> dict[str, dict]:
    """Label informative items not yet labelled. Returns all labels on disk."""
    done = {r["id"]: r["label"] for r in read_jsonl(LABELS_FILE)}
    todo = [it for it in items if not it.get("low_info") and it["id"] not in done]
    if limit:
        todo = todo[:limit]
    if not todo:
        return done
    client = anthropic.Anthropic()
    LABELS_FILE.parent.mkdir(parents=True, exist_ok=True)
    batches = list(_batches(todo))
    with LABELS_FILE.open("a", encoding="utf-8") as f:
        for n, batch in enumerate(batches, 1):
            print(f"  LLM batch {n}/{len(batches)} ({len(batch)} items)", file=sys.stderr)
            try:
                labels = _label_batch(client, batch)
            except anthropic.RateLimitError as e:
                print(f"  rate limited, stopping early (re-run to resume): {e}", file=sys.stderr)
                break
            except anthropic.APIStatusError as e:
                print(f"  API error {e.status_code}, skipping batch: {e.message}", file=sys.stderr)
                continue
            except anthropic.APIConnectionError as e:
                print(f"  connection error, stopping (re-run to resume): {e}", file=sys.stderr)
                break
            for iid, lab in labels.items():
                f.write(json.dumps({"id": iid, "label": lab}, ensure_ascii=False) + "\n")
                done[iid] = lab
            f.flush()
    return done

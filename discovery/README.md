# AI discovery engine

Answers: **from public feedback, why don't Urban Company customers book a second time within 90 days, and what brings back the ones who do?**

```
collect ──► clean ──► classify (Claude + keyword baseline) ──► bias-correct ──► report
 Play Store   dedupe       one codebook, JSON-schema output      star re-weighting   report.md
 App Store    redact PII   resumable batches                     source balancing    theme_shares.csv
 Reddit       recency      rules baseline for comparison         bootstrap 95% CI
 Trustpilot   low-info flag                                                          golden set ──► agreement %
 manual CSV (YouTube comments, investor letters, survey free text)                              + disagreements
```

## Run it (on your Mac - it needs open internet)

```bash
cd graduation-nextleap-project
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=...        # from console.anthropic.com; never commit it

python -m discovery all             # collect -> clean -> classify -> report -> golden
```

Classifying ~1,500 reviews with Claude costs a few US dollars. Try `--limit 50` first. Without a key, `python -m discovery all --rules-only` runs the whole pipeline on the keyword baseline.

Step by step:

| Command | What it does |
|---|---|
| `python -m discovery collect [--sources play_store,reddit]` | Fetches public feedback into `research/raw/source_*.jsonl`. If one source is blocked, the others still run. |
| `python -m discovery import file.csv --source youtube` | Adds hand-collected items. Use `research/manual_sources_template.csv`. |
| `python -m discovery clean [--since 2024-01-01]` | Merges, redacts phone numbers and emails, drops duplicates and old items, flags "nice app"-style items. |
| `python -m discovery classify [--rules-only] [--limit N]` | Tags each item with Claude (`claude-opus-5-5`, structured JSON) plus the keyword baseline. Resumes where it stopped. |
| `python -m discovery report` | Writes `research/discovery/report.md`, `theme_shares.csv` and `codebook.md`. |
| `python -m discovery golden` | Writes `research/discovery/golden_set.csv` with 20 stratified items for **blind** hand-labelling. |
| `python -m discovery agree` | Calculates agreement %, Cohen's kappa (AI vs you, and keyword rules vs you) and `golden_disagreements.md`. |

## Method (for the deck / evidence log)

**Codebook.** There are 11 barrier themes plus one positive "habit" theme, a rebook signal (won't return / will return / repeat user / unclear) and a service category. Each theme is marked as solvable from the customer side or not: pricing and professional management are out of scope per the brief. See `research/discovery/codebook.md`.

**Bias correction.** All of it is in `bias.py`:
1. **Star-rating skew.** Play reviews are sampled equally per star, then weighted by `population share ÷ sample share` using the app's real rating histogram. Raw review streams over-represent angry 1-star reviewers.
2. **Source volume.** Every source carries equal total weight, so Play's sheer volume doesn't drown out Reddit's detailed explanations.
3. **No-reason items.** Low-information and OTHER items are excluded from the reason shares.
4. **Uncertainty.** Every share has a 95% bootstrap interval.
5. **Flagged, not fixable here.** Silent churners (people who simply forget UC) rarely post, so *No trigger / forgot UC* and *Infrequent need* are under-counted. The survey and interviews have to size these.

The report shows raw, star-corrected and final shares side by side, plus how much each theme's rank moved. That makes the correction visible on a slide.

**Golden set.** You label 20 stratified items without seeing the AI's answers. `agree` then reports AI-vs-human agreement next to the keyword baseline's agreement. Each disagreement goes into `golden_disagreements.md` for you to mark *AI wrong / Human wrong / Ambiguous*. The *AI wrong* ones are your "AI rejected/corrected" examples for the evidence log.

## Privacy

Raw data stays in `research/raw/`, which is gitignored. Author names are replaced with salted hashes, and phone numbers and emails are redacted. The only things committed are aggregated outputs and the anonymised golden set.

## Tests

`python -m unittest discover -s tests` runs the whole pipeline offline on synthetic text. It needs no network and no API key.

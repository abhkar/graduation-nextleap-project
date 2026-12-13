# AI Evidence Log – NL_UrbanCompany

How AI was used at each step, what it was checked against, and where its output was rejected or corrected. Items marked **Pending** were not completed before the submission deadline; the reason is stated beside each.

## 1. Sources used

| Source | What it gave | How it was used | Link |
|---|---|---|---|
| UC Q4 FY26 shareholder letter | 83% of FY26 NTV from retained users (72% in FY22); 8.4M annual transacting users | Metric context (slide 2) | [PDF](https://uc-investor-reports.s3.ap-southeast-1.amazonaws.com/Urban_Company_Shareholders'_Letter_and_Results_Q4_FY26.pdf) |
| UC Q4 FY26 earnings call transcript | +24% users YoY; ~75% of the earliest cohort returned within two years | Metric context (slide 2) | [PDF](https://uc-investor-reports.s3.amazonaws.com/Urban_Company_Earnings_Call_Transcript_Q4_FY26.pdf) |
| UC annual report FY26 | Same 83% figure, described as repeat users | Cross-check of the letter | [PDF](https://nsearchives.nseindia.com/annual_reports/AR_29354_URBANCO_2025_2026_A_11537015_05062026193647.pdf) |
| Google Play, App Store, Reddit, Trustpilot | Public reviews and posts | AI discovery engine (`discovery/`) | **Pending:** the engine is built and unit-tested on offline data. The live run needs access to the review sites, which the build environment blocked, so no real counts exist yet. |
| Synthetic pre-test (6 Claude-simulated personas) | Task success and defects on the real MVP; **simulated, not customer evidence** | MVP iteration v1 → v2 (slide 8) | `research/synthetic/` |
| Survey (Google Form) | Screener + reasons for rebooking or not | Primary research | **Pending:** 0 real responses at submission. The form is built; the analysis script (`research/analyze_survey.py`) is tested only on a labelled synthetic file, which is not used as evidence. |
| Interviews + moderated MVP tests | Past behaviour; task success on the MVP | Problem validation, MVP testing | **Pending:** 0 real interviews and moderated tests completed at submission. The interview guide and test script are ready (`research/interview_and_test_script.md`). |

## 2. Where AI was used

| Step | AI role | Human check |
|---|---|---|
| Discovery engine | Claude tags each public review using one codebook: primary barrier, rebook signal, category, evidence quote. Output is constrained to a JSON schema. | Blind golden set of 20 items labelled by hand; agreement and Cohen's kappa compared with a keyword baseline |
| Bias correction | None (deterministic statistics): star re-weighting, source balancing, bootstrap CIs | Method reviewed; raw vs corrected shares shown side by side |
| Desk research | Web search summarised UC's public filings | Each number traced to the filing; conflicts noted (see §4) |
| Synthetic pre-test | Claude role-played 6 personas on plans produced by the real MVP (page driven by script, outputs recorded) | Every defect traced to a recorded output; fixes re-checked by re-running all 6 personas; labelled synthetic on every slide that uses it |
| MVP | Claude generates the personalised 90-day plan inside the product | Fixed service catalogue, day limits, no prices or offers; rule-based fallback; reviewed in moderated tests |
| Deck and log drafting | AI drafted structure and text | Every number links to `findings.json` or a cited source; no findings written without data |

## 3. Golden set (AI vs human)

Workflow: `python -m discovery golden` → hand-label `research/discovery/golden_set.csv` without seeing AI labels → `python -m discovery agree`.

| Measure | Value |
|---|---|
| Items labelled | **Pending:** golden set not labelled (needs the live engine run first) |
| Primary-theme agreement, Claude vs human | **Pending:** golden set not labelled (needs the live engine run first) |
| Cohen's kappa, Claude vs human | **Pending:** golden set not labelled (needs the live engine run first) |
| Primary-theme agreement, keyword baseline vs human | **Pending:** golden set not labelled (needs the live engine run first) |
| Rebook-signal agreement, Claude vs human | **Pending:** golden set not labelled (needs the live engine run first) |

## 4. Cases where AI output was rejected or corrected

1. **Conflicting user counts in AI-summarised filings.** The search summary of UC's letters showed two different FY25/FY26 user counts (6,538k/7,615k in some tables vs 6,788k/8,429k in the consolidated table). *Decision:* used only the consolidated figure (8.4M), and cited the letter rather than the summary.
2. **Unsupported claim about why people switch to local salons.** A web search for Reddit evidence on switching to local beauticians returned no relevant threads; the only nearby result was a Blind post and UC's own price pages. *Decision:* rejected. No claim about "local is cheaper" appears in the deck unless it shows up in our own engine, survey or interview data.
3. **Report design mixed positive drivers into the barrier shares.** The first version of the engine's report ranked "repeat / habit driver" alongside reasons customers don't return, which inflates the denominator. *Decision:* corrected. Barriers and positive drivers are now reported separately (`discovery/bias.py`, `BARRIERS_ONLY`).
4. **AI-written planner logic gave wrong or irrelevant advice.** In the synthetic pre-test, the planner logic (drafted with AI) put a geyser check first even in Chennai and Mumbai, told a couple without kids "Kids and a busy kitchen", and gave a lapsed customer a plan that was already overdue. *Decision:* rejected. Fixed in v2 (geyser question, trigger-matched reasons, plans start today for lapsed users, nothing overdue), and all 6 persona plans re-checked (`research/synthetic/mvp_outputs_v2.json`).
5. **Synthetic results not allowed to stand in for customers.** Simulated personas were judged by the same AI that helped build the product. *Decision:* v2 was not re-scored for intent; synthetic results are labelled on slides 4 and 8 and kept separate from survey and interview evidence.
6. **AI-generated survey data rejected as evidence.** A 50-row mock response workbook (and a mock research pack) were offered to fill the survey section. Both are marked as fictional by their own authors. Running `research/analyze_survey.py` on the workbook also found 13 self-contradictory answers (e.g. non-returners giving "no further need" as their reason while reporting a need), a sign of random generation. *Decision:* kept in `research/synthetic/survey/` only to test the analysis script; no figure from it is used as evidence. The survey section waits for real form responses.
7. **Pending: golden-set disagreements.** Cases where a human label overruled Claude will be listed here after the live run; none exist yet, so none are claimed.

## 5. Privacy

No names, phone numbers or addresses are stored. Review authors are salted hashes, and phone numbers and emails in review text are redacted. Raw data stays in `research/raw/` (gitignored). The MVP test log stores only a tester code.

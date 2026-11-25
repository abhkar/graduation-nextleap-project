# NextLeap PM Fellowship – Graduation Project (Urban Company)

Goal: increase the share of customers who complete another booking within 90 days of a completed booking.

## Contents
- `create_survey_form.gs` – Google Apps Script that builds the user survey + interview screener in Google Forms (paste into script.google.com and run `createSurveyForm`).

- `discovery/` – AI discovery engine: collects public feedback (Play Store, App Store, Reddit, Trustpilot, manual CSVs), tags it with Claude against a shared codebook, corrects for review bias and builds the golden set. See `discovery/README.md`.
- `research/discovery/` – engine outputs (report, theme shares, codebook, golden set). Raw data stays in `research/raw/` (gitignored).

## Planned
- Metric decomposition
- User research synthesis
- AI-native MVP
- AI evidence log

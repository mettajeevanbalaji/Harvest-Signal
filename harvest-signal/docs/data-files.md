# Data files

| File | Produced by | Notes |
| --- | --- | --- |
| `data/source_evidence.json` | Earlier Tavily search step (not part of this repo) | 75 sources, IDs `S1`-`S75`. Fields: `title`, `url`, `content`, `score`, `published_date`, `search_matches`, `source_id`. About 9 MB. |
| `data/gemini_raw.txt` | `python harvest.py run` | Raw model output (not edited). Its `analysis_date` is `2027-01-01` (model-guessed, see prompt-design.md). |
| `data/harvest_report.json` (+ `harvest_summary.md`, `state_sentiment.csv`) | `python harvest.py run` / `reparse` / `export` | Validated report. In the shipped copy `analysis_date` was corrected from `2026-12-06s` to `2026-12-06`; nothing else was changed. |

## Report schema (top level)

`analysis_date`, `festival`, `target_states`, `festival_dates`, `business_regions`, `state_wise_analysis`, `cultural_insights`, `sentiment_summary`, `historical_comparison`, `2027_outlook`, `source_quality_assessment`, `limitations`, `overall_findings`.

## What the shipped report says

- Festival dates are well supported (panchang and High Court calendar): Bhogi 14 Jan, Sankranti/Thai Pongal 15 Jan 2027.
- `business_regions` is empty and every sentiment is `Insufficient Evidence` (confidence Low): the 75 sources contain dates, culture and transport planning, but no sales, survey or revenue data.
- Kerala is treated as a temple-observance case (Makaravilakku), not a Pongal harvest-festival market.

To improve the business findings, add sources with actual commercial data (retail or textile association reports, booking or occupancy figures, mandi arrival series) to the evidence file and re-run.

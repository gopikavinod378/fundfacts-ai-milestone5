# FundFacts AI — Signal to Action

Evidence-led review intelligence → product action → customer clarity.

## Run locally
```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

Upload a CSV with `review_text` and `review_date` columns. Optional columns: `rating`, `app_version`, `review_id`, `source_url`.

## Included research sample
`data/groww_public_reviews_dec2026.csv` contains seven manually transcribed public Google Play review excerpts dated 9–30 November 2026. It is a small directional sample, not representative of all Groww users. See `data/source_log_public_reviews.md`.

## Important implementation status
The app performs exploratory TF-IDF/KMeans clustering, displays review excerpts, flags possible fee-related keywords, and drafts a weekly product pulse. The approval gate enables local downloads of a Notes JSON entry and an unsent email draft. **It does not connect to Google Docs, Notion, Gmail, or live MCP servers.** Do not claim those integrations are implemented.

## Fee evidence
The included sample does not establish recurring fee confusion. The app must not invent a fee issue. Official pricing references are listed in `SOURCE_LIST.md`; they support general fee information only.

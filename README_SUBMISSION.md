# Milestone 5 — Submission notes

## Prototype
Streamlit application for exploratory customer-review clustering, source-quote display, candidate fee-keyword detection, weekly pulse drafting, and an explicit approval gate.

## Review sample
Seven manually transcribed public Google Play review excerpts dated 9–30 November 2026. This is a small self-selected sample. Review source links and limitations are recorded in `data/source_log_public_reviews.md`.

## Key finding
The sample suggests themes around funding/withdrawal delays, order/position handling, and trading UI friction. It does **not** evidence recurring fee/charge confusion. Do not invent a fee complaint.

## Approval and MCP status
The prototype includes an approval checkbox before enabling local JSON and email-draft downloads. Live Google Docs/Gmail MCP actions are not implemented in this version. No email is sent and no external document is modified.

## Run
`py -m pip install -r requirements.txt` then `py -m streamlit run app.py`.

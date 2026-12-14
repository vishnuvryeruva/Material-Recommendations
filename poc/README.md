# Mygo Material Recommendation PoC

Quick PoC for Raghav: free-text item description → **Material Group** prediction (SAP-RPT-1.6) → matching **inventory materials**, showing only results above a confidence threshold.

## What it does

1. User enters item text (from purchase/item descriptions).
2. Predicts `Material Group` via:
   - **SAP-RPT playground** (`https://rpt.cloud.sap/api/predict`) when `RPT_API_TOKEN` is set, or
   - **Local heuristic** (token overlap) so the demo works without a token.
3. Searches `SAP Material Master` (~299k rows in SQLite) within that group.
4. Returns only **valid** recommendations when group confidence ≥ `MIN_CONFIDENCE`.

Later wiring (not in v1): Fiori → MDG CR, or MDG BAdI / ISLM side-by-side to Generative AI Hub.

## Setup

```bash
cd "Recommendation Engine"
source .venv/bin/activate   # or: python3 -m venv .venv && source .venv/bin/activate
pip install -r poc/requirements.txt

# Rebuild data extracts from the Excel files (already done once)
python poc/scripts/prepare_data.py

cp poc/.env.example poc/.env
# Optional: paste token from https://rpt.cloud.sap → Settings
# RPT_API_TOKEN=...
```

## Run

```bash
cd "Recommendation Engine"
source .venv/bin/activate
PYTHONPATH=. uvicorn poc.app.main:app --reload --port 8091
```

Open [http://127.0.0.1:8091](http://127.0.0.1:8091).

UI is an **OpenUI5** app (`sap_horizon` blue/white theme) under `poc/static/` (`Component.js`, XML view, controller).

### API

```bash
curl -s 'http://127.0.0.1:8091/api/health'
curl -s -X POST http://127.0.0.1:8091/api/recommend \
  -H 'Content-Type: application/json' \
  -d '{"query":"TMT BARS 12MM","use_rpt":false}'
```

## Data files

| Source | Role |
|---|---|
| `3. SAP Material Master.xlsx` | Inventory + labels for RPT context |
| `1. item-text.xlsx` | Sample user queries |
| `2. MATGROUPS.xlsx` | **Not used** (codes do not match master groups) |

Generated under `poc/data/`: `materials.db`, `rpt_context.csv`, `groups.json`, `sample_queries.json`.

## Mygo BTP next steps

1. Deploy this app (CF / Kyma) or keep local for demo.
2. Swap playground token for **AI Core extended** deployment of `sap-rpt-1.6` (same predict payload shape).
3. Attach UI as Fiori side panel / custom app that creates an **MDG change request** with accepted values.
4. Optionally replace custom HTTP with **ISLM** Generative AI scenario for S/4-native lifecycle.

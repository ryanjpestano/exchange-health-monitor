# Exchange Health Monitor

A single-page dashboard that monitors an ad exchange's daily economics by buyer. It diagnoses what changed and forecasts where each metric is heading.

**Live app:** served from GitHub Pages at `index.html`. It reads `exchange_daily_metrics.csv` from the same folder and re-reads it every 5 minutes.

## What it shows
- **Headline figures:** GP, GP margin against the floor, GP after serving cost, impressions, eCPM, timeout rate, and a 90-day GP forecast against a +10% goal.
- **Diagnostics:** rule-based alerts with evidence, a start date and a next step:
  - timeout spikes and timeout rate above a healthy level
  - volume decline hidden by rising prices
  - bid-rate drops
  - buyer or exchange margin below the floor
  - GP growth concentrated in one buyer
  - traffic-shaping candidates
  - a margin forecast below the floor
- **What moved GP:** each buyer's GP change over the last 30 days vs the prior 30, split into volume, price and margin effects.
- **Eight Grafana-style charts:** daily values with a 7-day average, a trend line and a forecast with an 80% band. Hover for values; click a legend row to hide or show a series.
- **Buyer scorecard:** the last 7 days against the prior 28, flagged with the same rules as the alerts.

## Data
`exchange_daily_metrics.csv` has one row per buyer per day:

| column | meaning |
|---|---|
| date | YYYY-MM-DD |
| buyer | demand partner |
| bid_requests_bn | bid requests sent (billions) |
| bid_rate | share of requests that received a bid |
| timeout_rate | share of requests the buyer did not answer in time |
| impressions_m | impressions won (millions) |
| buyer_spend_usd | buyer spend ($) |
| publisher_payout_usd | publisher payout ($) |

The data is synthetic. `generate_daily_data.py` generates it, and each buyer's 90-day totals match Quarter B of the case workbook. Replace the CSV with real data in the same format and the dashboard updates.

## Run locally
Keep `index.html` and the CSV in the same folder:
- `python -m http.server` in that folder, then open `http://localhost:8000`. The data loads automatically.
- Or open `index.html` directly and choose the CSV when asked (browsers block local file reads).

No build step and no dependencies. The Rubik font loads from Google Fonts and falls back to Arial when offline.

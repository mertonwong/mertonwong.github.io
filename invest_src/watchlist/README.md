# Watchlist schema

One JSON file per ticker: `TICKER.json` (e.g. `NVDA.json`, `0700.HK.json`, `BTC-USD.json`).

```json
{
  "ticker": "NVDA",
  "name": "NVIDIA",
  "markets": ["US"],
  "asset_class": "equity",
  "status": "watch",
  "target_buy": null,
  "fair_value_band": {"low": null, "high": null},
  "thesis": "",
  "key_risks": [],
  "competitors": [],
  "last_price": null,
  "last_price_at": null,
  "last_analysis_at": null,
  "analysis_summary": "",
  "notes": ""
}
```

- `status`: watch | held | paused | invalidated
- Only alert the user when price <= target_buy, or when analysis/target materially changes
- Noise with no impact on watched names: log quietly, do not notify

## Archive
Removed tickers are moved (not deleted) to `watchlist/_archive/`, `analysis/_archive/` and `market/fundamentals/_archive/`. All scripts glob `watchlist/*.json` non-recursively, so archived names are not polled or published.

Archived: GLW, ALAB, ARM, ANET, APH (2026-10-27); LEGN (2026-10-29); AAPL (2026-10-29); VICR (2026-10-30); VRT (2026-11-09); SNDK, TSM, QCOM, ETN (2026-11-16); MRVL, LITE, MU, COHR (2026-11-23).

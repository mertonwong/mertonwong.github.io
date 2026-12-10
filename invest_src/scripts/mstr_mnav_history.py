#!/usr/bin/env python3
"""MSTR mNAV history (strategy.com official daily series) for the MSTR detail-page chart.

Data file: /workspace/invest/market/mstr_mnav_history.json
Source: strategy.com charts page data endpoint
  https://api.strategy.com/btc/timeSeries?tickers=MSTR&metrics=mNav
  = the "mNAV" series on https://www.strategy.com/charts (Historical Charts).
Definition (strategy.com/notes): mNAV = MSTR class A share price / Net Bitcoin Per Share (USD),
  Net BTC = BTC holdings - (out-of-the-money converts and other debt + preferred notional - USD assets).
  strategy.com states that before 2026-07-23 "mNAV" meant a different (EV-based) metric; the series
  labelled mNAV in the endpoint is the new definition, published daily from 2026-06-15. Earlier dates
  are NOT filled in (no fabrication) -> the chart starts 2026-06-15.

Routine append: scripts/mstr_short_metrics.py (run by the US cash / pre-open polls) calls
  update() at the end of each run, so new daily closes are merged automatically. Standalone:
  python3 /workspace/invest/scripts/mstr_mnav_history.py
Merge rule: official values are upserted by date (official revisions win); existing dates are never
  deleted, so a truncated API response cannot shorten the history.
"""
from __future__ import annotations
import json, os, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
OUT = "/workspace/invest/market/mstr_mnav_history.json"
URL = "https://api.strategy.com/btc/timeSeries?tickers=MSTR&metrics=mNav"
HDR = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
       "Accept": "application/json", "Origin": "https://www.strategy.com", "Referer": "https://www.strategy.com/charts"}


def fetch_official(timeout=15):
    req = urllib.request.Request(URL, headers=HDR)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            import gzip; b = gzip.decompress(b)
    d = json.loads(b.decode("utf-8"))
    out = {}
    for s in d if isinstance(d, list) else []:
        if str(s.get("ticker", "")).upper() != "MSTR":
            continue
        for x in s.get("values") or []:
            v = x.get("mNav")
            if v is None:
                continue
            out[str(x["date"])[:10]] = float(v)
    return out


def _stats(series):
    if not series:
        return {}
    mx = max(series, key=lambda p: p[1]); mn = min(series, key=lambda p: p[1])
    vals = sorted(p[1] for p in series)
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    cur = series[-1]
    below = sum(1 for p in series if p[1] < cur[1])
    return {
        "start": series[0][0], "end": cur[0], "points": n,
        "current": [cur[0], cur[1]],
        "max": [mx[0], mx[1]], "max_dates": [p[0] for p in series if p[1] == mx[1]],
        "min": [mn[0], mn[1]], "min_dates": [p[0] for p in series if p[1] == mn[1]],
        "median": round(med, 3),
        "days_below_1": sum(1 for p in series if p[1] < 1),
        "pct_rank_current": round(below / n * 100),
    }


def update(verbose=False):
    st = {}
    if os.path.exists(OUT):
        try:
            st = json.load(open(OUT, encoding="utf-8"))
        except (OSError, ValueError):
            st = {}
    old = {p[0]: p[1] for p in st.get("series") or []}
    err = None
    try:
        new = fetch_official()
    except Exception as e:  # keep previous data
        new, err = {}, f"{type(e).__name__}: {e}"
    merged = dict(old)
    changed = 0
    for k, v in new.items():
        if merged.get(k) != v:
            changed += 1
        merged[k] = v
    series = [[k, merged[k]] for k in sorted(merged)]
    now = datetime.now(PT).isoformat(timespec="seconds")
    st.update({
        "ticker": "MSTR",
        "metric": "mNAV",
        "definition": "strategy.com 口径：MSTR 股价 ÷ 每股净 BTC 价值（Net BTC = 持币 − 价外可转债等债务 − 优先股名义本金 + USD 资产）",
        "source": "strategy.com 图表数据接口 api.strategy.com/btc/timeSeries（tickers=MSTR, metrics=mNav），日度收盘",
        "source_url": URL,
        "coverage_note": "strategy.com 公布的新口径 mNAV 日度序列从 2026-06-15 开始；更早日期官方未提供，未补造。",
        "updated_at": now if new else st.get("updated_at", now),
        "last_fetch_ok": err is None and bool(new),
        "last_error": err,
        "series": series,
        "stats": _stats(series),
    })
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(st, f, ensure_ascii=False, indent=1); f.write("\n")
    os.replace(tmp, OUT)
    if verbose:
        print(f"MSTR_MNAV_HISTORY points={len(series)} changed={changed} last={series[-1] if series else None}" + (f" error={err}" if err else ""))
    return st


if __name__ == "__main__":
    update(verbose=True)

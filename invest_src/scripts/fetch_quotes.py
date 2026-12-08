#!/usr/bin/env python3
"""Refresh card quotes: last price + the day-change % the source itself reports.

Usage:
  python3 scripts/fetch_quotes.py [--session us|asia|crypto|all] [--tickers A,B] [--dry-run]
  Daily-cadence tickers (update_cadence: "daily", e.g. HYPE) are skipped unless named in --tickers.

Sources (never compute the % from our own stale closes; never chartPreviousClose with range=2d):
  US equities   Yahoo chart meta (range=1d&interval=5m): regularMarketPrice vs meta.previousClose
  HK / A-share  gtimg qt.gtimg.cn: field 3 price, field 4 prior close, field 32 change %
  KR (.KS/.KQ)  Yahoo chart meta.previousClose (gtimg has no KR quotes)
  BTC           CoinGecko simple/price usd_24h_change            -> basis "24h"
  HYPE          Hyperliquid metaAndAssetCtxs markPx vs prevDayPx -> basis "24h" (CoinGecko fallback)

Writes into watchlist/<T>.json (only these keys):
  last_price, last_price_at, price_source,
  day_change_pct, day_change_basis ("day" | "24h"), day_change_price, previous_close, day_change_as_of
The dashboard shows day_change_pct only while day_change_price == last_price, so a poll that
hand-edits last_price without re-running this script will hide (not mis-show) the %.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PT = ZoneInfo("America/Los_Angeles")
UA = {"User-Agent": "Mozilla/5.0"}
ASIA = (".HK", ".SS", ".SZ", ".KS", ".KQ")


def _get(url, data=None, headers=None, timeout=12):
    h = dict(UA)
    h.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def now_iso():
    return datetime.now(PT).isoformat(timespec="seconds")


def ts_iso(epoch):
    return datetime.fromtimestamp(int(epoch), PT).isoformat(timespec="seconds")


def yahoo(sym):
    raw = _get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1d&interval=5m")
    m = json.loads(raw)["chart"]["result"][0]["meta"]
    px, prev = m.get("regularMarketPrice"), m.get("previousClose")
    if px is None or not prev:
        raise RuntimeError(f"yahoo {sym}: missing price/previousClose")
    pct = (float(px) / float(prev) - 1) * 100  # same as Yahoo's regularMarketChangePercent
    at = ts_iso(m["regularMarketTime"]) if m.get("regularMarketTime") else now_iso()
    return float(px), float(prev), round(pct, 2), at, f"Yahoo chart meta {sym}（previousClose 基准）", "day"


def gtimg(code):
    raw = _get(f"https://qt.gtimg.cn/q={code}").decode("gbk", "replace")
    f = raw.split('"')[1].split("~")
    px, prev, pct = float(f[3]), float(f[4]), float(f[32])
    t = f[30].strip()
    try:
        if "/" in t:
            dt = datetime.strptime(t, "%Y/%m/%d %H:%M:%S")
        else:
            dt = datetime.strptime(t[:14], "%Y%m%d%H%M%S")
        at = dt.replace(tzinfo=ZoneInfo("Asia/Shanghai")).astimezone(PT).isoformat(timespec="seconds")
    except Exception:
        at = now_iso()
    return px, prev, round(pct, 2), at, f"gtimg {code}（昨收基准）", "day"


def coingecko(cid):
    raw = _get(f"https://api.coingecko.com/api/v3/simple/price?ids={cid}&vs_currencies=usd&include_24hr_change=true")
    d = json.loads(raw)[cid]
    return float(d["usd"]), None, round(float(d["usd_24h_change"]), 2), now_iso(), f"CoinGecko {cid}（24h）", "24h"


def hyperliquid(coin):
    body = json.dumps({"type": "metaAndAssetCtxs"}).encode()
    meta, ctxs = json.loads(_get("https://api.hyperliquid.xyz/info", data=body,
                                 headers={"Content-Type": "application/json"}))
    i = [u["name"] for u in meta["universe"]].index(coin)
    px, prev = float(ctxs[i]["markPx"]), float(ctxs[i]["prevDayPx"])
    return px, prev, round((px / prev - 1) * 100, 2), now_iso(), f"Hyperliquid {coin} perp（24h）", "24h"


def xau_spot():
    """Spot gold: gold-api.com price; 24h % from GC=F (Yahoo "XAU" is the PHLX miners index — never use it)."""
    d = json.loads(_get("https://api.gold-api.com/price/XAU"))
    px = float(d["price"])
    at = datetime.fromisoformat(d["updatedAt"].replace("Z", "+00:00")).astimezone(PT).isoformat(timespec="seconds") if "PT" in globals() else now_iso()
    try:
        _, prev, pct, _, _, _ = yahoo("GC=F")
    except Exception:  # noqa: BLE001
        prev, pct = None, None
    return px, prev, pct, at, "gold-api.com XAU/USD spot（24h 涨跌取 GC=F）", "24h"


def source_for(t, d):
    t = t.upper()
    if t == "XAU":
        return [xau_spot]
    if t == "BTC":
        return [lambda: coingecko("bitcoin"), lambda: yahoo("BTC-USD")]
    if t == "HYPE":
        return [lambda: hyperliquid("HYPE"), lambda: coingecko("hyperliquid")]
    if t.endswith(".HK"):
        return [lambda: gtimg("hk" + t[:-3].zfill(5)), lambda: yahoo(t)]
    if t.endswith(".SS"):
        return [lambda: gtimg("sh" + t[:-3]), lambda: yahoo(t)]
    if t.endswith(".SZ"):
        return [lambda: gtimg("sz" + t[:-3]), lambda: yahoo(t)]
    if t.endswith((".KS", ".KQ")):
        return [lambda: yahoo(t)]
    return [lambda: yahoo(t.replace(".", "-"))]


def session_of(t, d):
    if t.upper() == "XAU":
        return "us"  # gold: refreshed/alerted only on US pre-open / cash polls (user 2026-12-08)
    if (d.get("asset_class") == "crypto") or t in ("BTC", "HYPE"):
        return "crypto"
    return "asia" if t.endswith(ASIA) else "us"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--session", default="all", choices=["us", "asia", "crypto", "all"])
    ap.add_argument("--tickers", default="")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    want = {x.strip().upper() for x in a.tickers.split(",") if x.strip()}
    ok, bad = 0, []
    ran_xau = False
    for p in sorted(glob.glob(os.path.join(ROOT, "watchlist", "*.json"))):
        t = os.path.basename(p)[:-5]
        if t.upper() == "README":
            continue
        d = json.load(open(p, encoding="utf-8"))
        if want and t.upper() not in want:
            continue
        if not want and a.session != "all" and session_of(t, d) != a.session:
            continue
        if not want and str(d.get("update_cadence") or "").lower() == "daily":
            continue  # e.g. HYPE: only its own daily routine refreshes it (--tickers HYPE)
        res, err = None, None
        for fn in source_for(t, d):
            try:
                res = fn()
                break
            except Exception as e:  # noqa: BLE001
                err = e
        if not res:
            bad.append(f"{t}: {err}")
            continue
        px, prev, pct, at, src, basis = res
        if t.upper() == "XAU":
            ran_xau = True
        print(f"{t:10s} {px:>14,.4f}  {pct:+6.2f}% ({basis})  {src}")
        ok += 1
        if a.dry_run:
            continue
        d.update({
            "last_price": round(px, 4),
            "last_price_at": at,
            "price_source": src,
            "day_change_pct": pct,
            "day_change_basis": basis,
            "day_change_price": round(px, 4),
            "previous_close": prev,
            "day_change_as_of": at,
        })
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.replace(tmp, p)
    if ran_xau and not a.dry_run:
        # XAU hook: refresh drivers + valuation-anchor inputs (market/xau_metrics.json)
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "xau_metrics.py"), "--from-hook"], capture_output=True, text=True, timeout=120)
        print((r.stdout or r.stderr).strip()[:400])
    print(json.dumps({"ok": ok, "failed": bad}, ensure_ascii=False))
    return 1 if bad and not ok else 0


if __name__ == "__main__":
    sys.exit(main())

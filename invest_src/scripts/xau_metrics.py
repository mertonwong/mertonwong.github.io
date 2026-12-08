#!/usr/bin/env python3
"""XAU (spot gold, USD/oz) price drivers + valuation-anchor inputs.

Writes /workspace/invest/market/xau_metrics.json (dashboard 黄金 panels; PBoC series is merged
from market/pboc_gold.json by the server). Also refreshes watchlist/XAU.json price unless --from-hook.
  spot      gold-api.com XAU/USD (never Yahoo "XAU" = PHLX gold & silver miners index)
  24h %     GC=F (COMEX front month) vs previousClose
  drivers   GLD, DXY (DX-Y.NYB), Brent (BZ=F), WTI (CL=F), silver (SI=F), S&P 500 (^GSPC); FRED DFII10/DGS10/M2SL
  derived   gold/M2, gold/oil, gold/silver, gold/SPX, AISC multiple, above-ground stock value, share of global debt
The percentile labels in watchlist XAU.json valuation_read are a manual read (monthly history since 2000-09);
this script only refreshes the live ratio values in `derived.anchor_values`.
Called by fetch_quotes.py after XAU in the "us" session. (Rewritten 2026-12-08 after box reset.)
"""
from __future__ import annotations
import json, os, sys, urllib.request
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
PT = ZoneInfo("America/Los_Angeles")
ROOT = "/workspace/invest"; OUT = f"{ROOT}/market/xau_metrics.json"; WL = f"{ROOT}/watchlist/XAU.json"
OZ_PER_T = 32150.7466

def get(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read().decode("utf-8", "ignore")

def yq(sym):
    m = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1d&interval=5m"))["chart"]["result"][0]["meta"]
    px = float(m["regularMarketPrice"]); prev = m.get("previousClose") or m.get("chartPreviousClose")
    return {"price": round(px, 4), "prev_close": prev, "chg_pct": round((px / prev - 1) * 100, 2) if prev else None,
            "as_of": datetime.fromtimestamp(m["regularMarketTime"], PT).isoformat(timespec="seconds")}

def fred(sid):
    rows = [l.split(",") for l in get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}").strip().splitlines()[1:]]
    rows = [r for r in rows if len(r) == 2 and r[1] not in (".", "")]
    return rows[-1][0], float(rows[-1][1])

def spot():
    d = json.loads(get("https://api.gold-api.com/price/XAU"))
    at = datetime.fromisoformat(d["updatedAt"].replace("Z", "+00:00")).astimezone(PT).isoformat(timespec="seconds")
    return {"price": float(d["price"]), "as_of": at, "source": "gold-api.com XAU/USD spot", "is_spot": True}

def main():
    from_hook = "--from-hook" in sys.argv
    st = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {"ticker": "XAU", "unit": "USD/oz", "manual": {}}
    errors = []
    try: st["spot"] = spot()
    except Exception as e: errors.append(f"spot: {type(e).__name__}")
    for key, sym in (("gc_futures", "GC=F"), ("gld", "GLD"), ("dxy", "DX-Y.NYB"), ("brent", "BZ=F"), ("wti", "CL=F"), ("silver", "SI=F"), ("spx", "^GSPC")):
        try:
            q = yq(sym)
            if key == "gld" and st.get("spot", {}).get("price"):
                q["per_oz"] = round(q["price"] / st["spot"]["price"], 4); q["usd_per_gld_share_equiv"] = None
            st[key] = q
        except Exception as e: errors.append(f"{sym}: {type(e).__name__}")
    for key, sid in (("real_10y", "DFII10"), ("nominal_10y", "DGS10")):
        try: d, v = fred(sid); st[key] = {"pct": v, "as_of": d, "source": f"FRED {sid}"}
        except Exception as e: errors.append(f"FRED {sid}: {type(e).__name__}")
    try: d, v = fred("M2SL"); st["m2"] = {"usd_bn": v, "as_of": d, "source": "FRED M2SL"}
    except Exception as e: errors.append(f"FRED M2SL: {type(e).__name__}")
    if st.get("real_10y") and st.get("nominal_10y"):
        st["breakeven_10y_pct"] = round(st["nominal_10y"]["pct"] - st["real_10y"]["pct"], 2)
    S = (st.get("spot") or {}).get("price"); man = st.get("manual") or {}; der = dict(st.get("derived") or {})
    if S:
        ag = (man.get("above_ground_t") or {}).get("value"); debt = (man.get("global_debt_usd_tn") or {}).get("value")
        if ag:
            der["gold_stock_mcap_usd_tn"] = round(S * ag * OZ_PER_T / 1e12, 2)
            if debt: der["share_of_global_debt_pct"] = round(der["gold_stock_mcap_usd_tn"] / debt * 100, 1)
        if st.get("m2"): der["gold_to_m2"] = round(S / st["m2"]["usd_bn"], 3)
        med = (man.get("aisc") or {}).get("median_q3_2026")
        if med: der["aisc_multiple_median_q3"] = round(S / med, 2)
        av = {}
        for k, key in (("gold_oil_wti", "wti"), ("gold_oil_brent", "brent"), ("gold_silver", "silver"), ("gold_spx", "spx")):
            p = (st.get(key) or {}).get("price")
            if p: av[k] = round(S / p, 3)
        av["as_of"] = st["spot"]["as_of"]; der["anchor_values"] = av
    st["derived"] = der; st["errors"] = errors
    st["generated_at"] = datetime.now(PT).isoformat(timespec="seconds"); st["ticker"] = "XAU"; st["unit"] = "USD/oz"
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(st, f, ensure_ascii=False, indent=2); f.write("\n")
    os.replace(tmp, OUT)
    if S and not from_hook and os.path.exists(WL):
        w = json.load(open(WL, encoding="utf-8")); gc = st.get("gc_futures") or {}
        w.update({"last_price": round(S, 2), "last_price_at": st["spot"]["as_of"], "price_source": "gold-api.com XAU/USD spot（24h 涨跌取 GC=F）",
                  "day_change_pct": gc.get("chg_pct"), "day_change_basis": "24h", "day_change_price": round(S, 2),
                  "previous_close": gc.get("prev_close"), "day_change_as_of": st["spot"]["as_of"]})
        with open(WL + ".tmp", "w", encoding="utf-8") as f: json.dump(w, f, ensure_ascii=False, indent=2); f.write("\n")
        os.replace(WL + ".tmp", WL)
    try:  # 7-anchor history file (static history, refreshed weekly; current point every run)
        import subprocess
        subprocess.run([sys.executable, f"{ROOT}/scripts/xau_anchor_history.py"], timeout=120, check=False, capture_output=True)
    except Exception as e: errors.append(f"anchor_history: {type(e).__name__}")
    print(f"XAU_METRICS spot={S} gc24h={(st.get('gc_futures') or {}).get('chg_pct')}% gold/M2={der.get('gold_to_m2')} AISCx={der.get('aisc_multiple_median_q3')} "
          f"anchors={der.get('anchor_values')}" + (f" errors={errors}" if errors else ""))
    return 0

if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""MSTR short-monitor metrics (display-only, never alerts).

Writes /workspace/invest/market/mstr_short_metrics.json, rendered on the MSTR card/detail:
  mNAV (strategy.com definition: share price / net BTC per share), STRC price, STRC dividend
  rate (% p.a.), IBKR borrow fee (stock-loan file via ChartExchange).
Run alongside the US cash and pre-open polls:  python3 scripts/mstr_short_metrics.py
Refresh-only: no ALERT_CANDIDATE lines, no alert state (user rule 2026-12-06 t184u).

Live inputs each run: Nasdaq.com quotes (MSTR + STRC/STRF/STRK/STRD; Yahoo fallback),
CoinGecko BTC, ChartExchange borrow fee. Slow inputs are carried from the previous file and
edited by hand when a new 8-K lands (holdings.btc / usd_reserve / debt / pref / fdso, STRC rate):
the script flags `holdings.new_8k_pending` when EDGAR shows an 8-K newer than holdings.latest_8k.
(Rewritten 2026-12-08 after the box reset; original lost.)
"""
from __future__ import annotations
import json, os, re, sys, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
PT = ZoneInfo("America/Los_Angeles")
OUT = "/workspace/invest/market/mstr_short_metrics.json"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
      "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9",
      "Origin": "https://www.nasdaq.com", "Referer": "https://www.nasdaq.com/"}
SEC_UA = {"User-Agent": "InvestWatch research investbot@users.noreply.github.com", "Accept": "application/json", "Accept-Encoding": "gzip, deflate"}
PREFS = ["STRC", "STRF", "STRK", "STRD"]

def get(url, timeout=8, headers=None):
    req = urllib.request.Request(url, headers=headers or UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        b = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            import gzip; b = gzip.decompress(b)
        return b.decode("utf-8", "ignore")

def num(s):
    if s is None: return None
    s = str(s).replace("$", "").replace(",", "").replace("%", "").strip()
    try: return float(s)
    except ValueError: return None

def nasdaq_quote(sym):
    d = json.loads(get(f"https://api.nasdaq.com/api/quote/{sym}/info?assetclass=stocks"))["data"]
    p = d["primaryData"]; px = num(p.get("lastSalePrice"))
    if px is None: raise ValueError("no price")
    chg = num(p.get("percentageChange")); net = num(p.get("netChange"))
    close = round(px - net, 4) if net is not None else None
    return {"price": px, "as_of_text": p.get("lastTradeTimestamp"), "close": close, "close_as_of_text": "prior close",
            "prev_close": None, "chg_pct": chg, "session": d.get("marketStatus"), "source": f"Nasdaq.com real-time quote {sym}"}

def yahoo_quote(sym):
    d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1d&interval=5m"))
    m = d["chart"]["result"][0]["meta"]; px = m["regularMarketPrice"]; prev = m.get("previousClose") or m.get("chartPreviousClose")
    return {"price": px, "as_of_text": datetime.fromtimestamp(m["regularMarketTime"], PT).isoformat(timespec="seconds"), "close": prev,
            "close_as_of_text": "previousClose", "prev_close": prev, "chg_pct": round((px / prev - 1) * 100, 2) if prev else None,
            "session": None, "source": f"Yahoo chart {sym}"}

def borrow_chartexchange():
    t = get("https://chartexchange.com/symbol/nasdaq-mstr/borrow-fee/", headers={"User-Agent": "Mozilla/5.0"})
    t2 = re.sub(r"<!--.*?-->", "", t)
    m = re.search(r"As of <strong>([^<]+)</strong>, there were <strong>([\d,]+)</strong> shares available with a fee of <strong>([\d.]+)\s*%", t2)
    if not m:
        m2 = re.search(r'fee of \\",\[\\"\$\\",\\"strong\\",null,\{\\"children\\":\[\\"([\d.]+)', t)
        if not m2: raise ValueError("borrow fee not found")
        return {"fee_pct": float(m2.group(1))}
    return {"as_of_est": m.group(1), "shares_available": int(m.group(2).replace(",", "")), "fee_pct": float(m.group(3))}

def latest_8k():
    d = json.loads(get("https://data.sec.gov/submissions/CIK0001050446.json", headers=SEC_UA))
    r = d["filings"]["recent"]
    for form, acc, doc, fd in zip(r["form"], r["accessionNumber"], r["primaryDocument"], r["filingDate"]):
        if form == "8-K":
            return fd, f"https://www.sec.gov/Archives/edgar/data/1050446/{acc.replace('-', '')}/{doc}"
    return None, None

def main():
    st = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    errors = []
    prices = st.get("prices") or {}
    for s in ["MSTR"] + PREFS:
        try: prices[s] = nasdaq_quote(s)
        except Exception as e:
            errors.append(f"nasdaq_quote {s}: {type(e).__name__}")
            try: prices[s] = yahoo_quote(s)
            except Exception as e2: errors.append(f"quote: {type(e2).__name__}: yahoo chart {s} unavailable")
    btc = st.get("btc") or {}
    try:
        px = json.loads(get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd"))["bitcoin"]["usd"]
        btc = {"price": float(px), "as_of": datetime.now(PT).isoformat(timespec="seconds"), "source": "CoinGecko"}
    except Exception as e: errors.append(f"btc: {type(e).__name__}")
    h = st.get("holdings") or {}
    try:
        fd, url = latest_8k()
        if url and url != h.get("latest_8k"):
            h["new_8k_pending"] = {"filed": fd, "doc": url, "note": "newer 8-K than holdings.latest_8k: read it and update btc/usd_reserve/debt/pref/fdso and STRC rate by hand"}
        else: h.pop("new_8k_pending", None)
    except Exception as e: errors.append(f"edgar: {type(e).__name__}")
    mq = prices.get("MSTR") or {}; P = mq.get("price"); B = btc.get("price")
    mn = dict(st.get("mnav") or {})
    if P and B and h.get("btc") and h.get("fdso_m"):
        usd = (h.get("usd_reserve_musd") or 0) + (h.get("usd_cash_musd") or 0)
        btc_val = h["btc"] * B / 1e6
        net = (btc_val + usd - h["debt_musd"] - h["pref_musd"]) / h["fdso_m"]
        mcap = P * h["fdso_m"]
        mn.update({"btc_price": B, "mstr_price": P, "mstr_price_as_of": mq.get("as_of_text"), "btc_price_as_of": btc.get("as_of"),
                   "mstr_session": mq.get("session"), "mstr_close": mq.get("close"),
                   "net_btc_per_share": round(net, 2), "btc_nav_per_share_gross": round(btc_val / h["fdso_m"], 2),
                   "strategy_def": round(P / net, 2) if net > 0 else None,
                   "strategy_def_at_close_px": round(mq["close"] / net, 3) if mq.get("close") and net > 0 else None,
                   "ev_based": round((mcap + h["debt_musd"] + h["pref_musd"] - usd) / btc_val, 3),
                   "simple_mcap_over_btc_nav": round(mcap / btc_val, 3),
                   "diluted_mcap_musd": round(mcap), "btc_value_musd": round(btc_val),
                   "inputs": {"btc": h["btc"], "usd_assets_musd": round(usd, 1), "debt_musd": h["debt_musd"], "pref_musd": h["pref_musd"], "fdso_m": h["fdso_m"]}})
    sc = dict(st.get("strc") or {}); q = prices.get("STRC") or {}
    if q.get("price"):
        sc.update({"price": q["price"], "as_of": q.get("as_of_text"), "close": q.get("close"), "close_as_of": q.get("close_as_of_text"),
                   "discount_to_par_pct": round((q["price"] / (sc.get("par") or 100) - 1) * 100, 2), "chg_pct": q.get("chg_pct")})
        if sc.get("rate_pct"): sc["current_yield_pct"] = round(sc["rate_pct"] * (sc.get("par") or 100) / q["price"], 2)
    sh = dict(st.get("short") or {}); bo = dict(sh.get("borrow") or {})
    try:
        bo.update(borrow_chartexchange()); bo["source"] = "Interactive Brokers stock-loan file via ChartExchange (single lender; availability is capped at 10M in the feed)"; bo.pop("stale", None)
    except Exception as e:
        errors.append(f"borrow: {type(e).__name__}"); bo["stale"] = True
    sh["borrow"] = bo
    st.update({"generated_at": datetime.now(PT).isoformat(timespec="seconds"), "prices": prices, "btc": btc, "holdings": h,
               "mnav": mn, "strc": sc, "short": sh, "errors": errors})
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(st, f, ensure_ascii=False, indent=2); f.write("\n")
    os.replace(tmp, OUT)
    f2 = lambda x, d=2: "-" if x is None else f"{x:.{d}f}"
    print(f"MSTR_METRICS (display-only, no alert) mNAV={f2(mn.get('strategy_def'))}x STRC=${f2(sc.get('price'))} "
          f"rate={f2(sc.get('rate_pct'))}% borrow={f2(bo.get('fee_pct'))}% MSTR=${f2(P)} BTC={f2(B,0)}"
          + (" NEW_8K_PENDING" if h.get("new_8k_pending") else "") + (f" errors={errors}" if errors else ""))
    try:  # append latest official daily mNAV to market/mstr_mnav_history.json (detail-page chart)
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import mstr_mnav_history
        h = mstr_mnav_history.update()
        hs = h.get("series") or []
        print(f"MSTR_MNAV_HISTORY points={len(hs)} last={hs[-1] if hs else None}" + ("" if h.get("last_fetch_ok") else f" fetch_failed={h.get('last_error')}"))
    except Exception as e:
        print(f"MSTR_MNAV_HISTORY skipped: {type(e).__name__}")
    return 0

if __name__ == "__main__":
    sys.exit(main())

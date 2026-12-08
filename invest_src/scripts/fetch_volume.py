#!/usr/bin/env python3
"""Relative volume (RVOL) for watchlist stocks + key indices/ETFs.
Usage: .venv/bin/python scripts/fetch_volume.py [--session us|asia|all]
Writes market/volume/latest.json. RVOL = today's (partial) volume / 20d avg of prior full days.
Intraday RVOL is NOT time-adjusted: also reports pace_rvol (scaled by elapsed session fraction) for US names.
Flags: rvol>=2 (or pace_rvol>=2 after first hour). Read-only; never touches watchlist JSON.
"""
import json, glob, os, sys, datetime as dt
import yfinance as yf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"BTC", "HYPE", "XAU"}  # XAU: spot gold has no exchange volume
INDEX = {"SPY": "S&P500 ETF", "QQQ": "Nasdaq100 ETF", "SMH": "半导体 ETF", "^KS11": "KOSPI", "^HSI": "恒指"}
ASIA_SUFFIX = (".KS", ".HK", ".SS", ".SZ")

def tickers(session):
    out = []
    for f in glob.glob(os.path.join(ROOT, "watchlist", "*.json")):
        t = os.path.basename(f)[:-5]
        if t in SKIP: continue
        asia = t.endswith(ASIA_SUFFIX)
        if session == "all" or (session == "asia") == asia: out.append(t)
    idx = [k for k in INDEX if session == "all" or ((session == "asia") == k.startswith("^"))]
    return out, idx

def us_elapsed_frac():
    now = dt.datetime.now(dt.timezone(dt.timedelta(hours=-4)))  # ET approx (EDT)
    o = now.replace(hour=9, minute=30, second=0, microsecond=0)
    f = (now - o).total_seconds() / (6.5 * 3600)
    return max(0.0, min(1.0, f))

def main():
    session = "all"
    if "--session" in sys.argv: session = sys.argv[sys.argv.index("--session") + 1]
    names, idx = tickers(session)
    syms = [s.replace("BRK.B", "BRK-B") for s in names] + idx
    data = yf.download(syms, period="35d", interval="1d", group_by="ticker", progress=False, threads=True, auto_adjust=False)
    frac = us_elapsed_frac()
    res, flags = {}, []
    for s in syms:
        try:
            v = data[s]["Volume"].dropna()
            if len(v) < 21: continue
            today, avg = float(v.iloc[-1]), float(v.iloc[-21:-1].mean())
            if avg <= 0: continue
            rv = today / avg
            key = s.replace("BRK-B", "BRK.B")
            asia = key.endswith(ASIA_SUFFIX) or key.startswith("^")
            pace = rv / frac if (not asia and 0.1 < frac < 1.0) else rv
            r = {"date": str(v.index[-1].date()), "vol": int(today), "avg20": int(avg),
                 "rvol": round(rv, 2), "pace_rvol": round(pace, 2), "label": INDEX.get(key)}
            r["flag"] = rv >= 2 or (frac >= 0.15 and pace >= 2.0)
            res[key] = r
            if r["flag"]: flags.append(key)
        except Exception as e:
            print("skip", s, e, file=sys.stderr)
    out = {"as_of": dt.datetime.now().isoformat(timespec="seconds"), "session": session,
           "us_elapsed_frac": round(frac, 2), "flags": flags, "data": res}
    path = os.path.join(ROOT, "market", "volume", "latest.json")
    old = {}
    if os.path.exists(path) and session != "all":
        try: old = json.load(open(path)).get("data", {})
        except Exception: pass
    old.update(res); out["data"] = old
    json.dump(out, open(path, "w"), ensure_ascii=False, indent=1)
    print(json.dumps({"n": len(res), "flags": {k: res[k]["rvol"] for k in flags}}, ensure_ascii=False))

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Street band sweep: compare watchlist street_pt_low/avg/high to stockanalysis.com
(S&P Global consensus + TipRanks latest actions) for all US-listed watchlist tickers.

Usage:
  python3 street_band_sweep.py            # report only (JSON to stdout + /workspace/invest/logs/street_sweep_latest.json)
  python3 street_band_sweep.py --apply    # also write flagged low/avg/high into watchlist JSON (+ street_pt_source)

Flags a ticker when: S&P low < our low by >3% (bearish outlier missing — sync same day),
S&P high > our high by >3% (bullish outlier missing), avg drift >3%, or a Sell/Underweight/
Initiates/Downgrade action appears in the latest-5 table within 10 days.
Born from 2026-10-05 weekly audit: NBIS Redburn Sell $84 (9/21–25) sat outside street_pt_low for 2 weeks.
"""
import argparse, html, json, re, subprocess, sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

PT = ZoneInfo("America/Los_Angeles")
WL = Path("/workspace/invest/watchlist")
OUT = Path("/workspace/invest/logs/street_sweep_latest.json")
SKIP = {"BTC", "TEMPLATE", "XAU"}  # XAU: commodity, street band is bank 2027 targets (manual)
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36"

def num(s):
    return float(s.replace(",", "").rstrip(".")) if s else None

def fetch(t):
    url = f"https://stockanalysis.com/stocks/{t.lower()}/forecast/"
    h = subprocess.run(["curl", "-s", "-m", "20", "--compressed", "-H", f"User-Agent: {UA}",
                        "-H", "Accept: text/html,application/xhtml+xml", "-H", "Accept-Language: en-US,en;q=0.9", url],
                       capture_output=True, text=True).stdout
    m = re.search(r'average price target of \$([0-9.,]+).{0,200}?lowest is \$([0-9.,]+).{0,40}?highest is \$([0-9.,]+)', h, re.S)
    txt = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h)))
    i = txt.find("Latest Forecasts")
    latest = txt[i:i + 1200] if i >= 0 else ""
    latest = latest.split("More Analyst")[0]
    return (num(m.group(2)), num(m.group(1)), num(m.group(3))) if m else (None, None, None), latest

# 2026-10-19 weekly audit: unregulated / LLM-drafted shops that publish "fair value today" (not a 12m PT)
# are logged but must NOT move street_pt_low/high (JLPascual Sell TSM $262 / ASML $749 distorted the band).
LOW_QUALITY_SOURCES = ("JLPascual",)

def recent_flags(latest, days=10):
    today = datetime.now(PT).date()
    hits = []
    R = r"(Strong Sell|Sell|Underweight|Underperform|Reduce|Hold|Neutral|Buy|Strong Buy|Outperform|Overweight)"
    A = r"(Initiates|Downgrades|Upgrades|Maintains|Reiterates)"
    P = r"(\$[0-9,]+(?: → \$[0-9,]+)?|n/a)"
    for mm in re.finditer(R + " " + A + " " + P + r" (?:[+-]?[0-9.]+%|n/a) ([A-Z][a-z]{2} \d{1,2}, \d{4})", latest):
        rating, action, pt, d = mm.groups()
        ctx = latest[max(0, mm.start() - 120):mm.start()]
        firm = re.split(r"\d{4} |Date ", ctx)[-1].strip()
        firm = re.sub(r"\s+" + R + " " + A + " " + P + "$", "", firm)
        try:
            dt = datetime.strptime(d, "%b %d, %Y").date()
        except ValueError:
            continue
        if (today - dt).days <= days and (rating in ("Strong Sell", "Sell", "Underweight", "Underperform", "Reduce") or action in ("Initiates", "Downgrades", "Upgrades")):
            tag = "[LOWQ: log only, do not move band] " if any(q in firm for q in LOW_QUALITY_SOURCES) else ""
            hits.append(f"{tag}{firm} | {rating} {action} {pt} {d}")
    return hits

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--apply", action="store_true"); a = ap.parse_args()
    rep = {"ts": datetime.now(PT).isoformat(timespec="seconds"), "tickers": {}}
    for f in sorted(WL.glob("*.json")):
        t = f.stem
        if t in SKIP: continue
        d = json.loads(f.read_text())
        mk = " ".join(d.get("markets") or []) if isinstance(d.get("markets"), list) else str(d.get("markets") or "")
        if re.search(r"\.(HK|KS|SS|SZ)$", t): continue
        (lo, av, hi), latest = fetch(t)
        if lo is None:
            rep["tickers"][t] = {"error": "parse_failed"}; continue
        ol, oa, oh = d.get("street_pt_low"), d.get("street_pt_avg"), d.get("street_pt_high")
        flags = []
        pinned = d.get("street_pt_low_pinned")  # named independent outlier (e.g. TSLA GLJ $25): never overwrite low (2026-11-23)
        if pinned: lo = ol
        if pinned: pass
        elif ol and lo < ol * 0.97: flags.append(f"LOW_OUTLIER_MISSING {ol}->{lo}")
        if (not pinned) and ol and lo > ol * 1.03 and not any(x.startswith("LOW_OUTLIER") for x in flags): flags.append(f"LOW_STALE {ol}->{lo}")
        if oh and hi > oh * 1.03: flags.append(f"HIGH_OUTLIER_MISSING {oh}->{hi}")
        elif oh and hi < oh * 0.97: flags.append(f"HIGH_STALE {oh}->{hi}")
        if oa and abs(av / oa - 1) > 0.03: flags.append(f"AVG_DRIFT {oa}->{av}")
        acts = recent_flags(latest)
        rep["tickers"][t] = {"ours": [ol, oa, oh], "sp": [lo, av, hi], "flags": flags, "recent_actions": acts}
        if a.apply and flags:
            d["street_pt_low"], d["street_pt_avg"], d["street_pt_high"] = lo, av, hi
            d["street_pt_source"] = f"stockanalysis (S&P Global) sweep {datetime.now(PT).date()}" + (f"; recent: {'; '.join(acts[:3])}" if acts else "")
            f.write_text(json.dumps(d, ensure_ascii=False, indent=2))
    OUT.write_text(json.dumps(rep, ensure_ascii=False, indent=1))
    json.dump(rep, sys.stdout, ensure_ascii=False, indent=1)

if __name__ == "__main__":
    main()

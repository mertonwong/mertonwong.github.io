#!/usr/bin/env python3
"""PBoC monthly gold purchases → /workspace/invest/market/pboc_gold.json (XAU detail panel).

Source: SAFE 官方储备资产 yearly xlsx (www.safe.gov.cn → 统计数据 → 官方储备资产（YYYY年）), gold row in 万盎司.
tonnes = 万盎司 × 10,000 × 31.1034768 g / 1e6.  SAFE publishes ~7th of each month for the prior month-end.
  python3 scripts/pboc_gold.py --if-due      # fetch only on/after the 8th when last month is missing (US polls)
  python3 scripts/pboc_gold.py --force       # fetch now
  python3 scripts/pboc_gold.py --add 2026-12 7950   # manual entry (万盎司) if SAFE fetch fails
Also mirrors the headline into market/xau_metrics.json manual.pboc. Prints PBOC_NEW / PBOC_NOT_DUE / PBOC_UP_TO_DATE / PBOC_DUE_FETCH_FAILED.
(Rewritten 2026-12-08 after box reset.)
"""
from __future__ import annotations
import io, json, os, re, sys, urllib.request
from datetime import date, datetime
from zoneinfo import ZoneInfo
PT = ZoneInfo("America/Los_Angeles")
OUT = "/workspace/invest/market/pboc_gold.json"; XAU = "/workspace/invest/market/xau_metrics.json"
T_PER_10K_OZ = 0.311034768
BASE = "https://www.safe.gov.cn"

def get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=25) as r:
        b = r.read()
    return b if binary else b.decode("utf-8", "ignore")

def fetch_year(year):
    idx = get(f"{BASE}/safe/whcb/index.html")
    m = re.search(r'href="([^"]+)"[^>]*>官方储备资产（%d年）' % year, idx)
    if not m: raise RuntimeError(f"no SAFE page for {year}")
    page = get(BASE + m.group(1))
    x = re.search(r'href="([^"]+\.xlsx)"', page)
    if not x: raise RuntimeError("no xlsx link")
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(get(BASE + x.group(1), binary=True)), data_only=True)
    rows = [list(r) for r in wb.worksheets[0].iter_rows(values_only=True)]
    hdr = next(r for r in rows if r and str(r[0] or "").strip().startswith("项目"))
    oz = next(r for r in rows if any(isinstance(c, str) and "万盎司" in c for c in r[1:]))
    out = {}
    for i, h in enumerate(hdr):
        if h is None or i == 0: continue
        mm = re.match(r"(\d{4})\.(\d{1,2})", f"{float(h):.2f}" if isinstance(h, (int, float)) else str(h))
        if not mm or not isinstance(oz[i], str): continue
        v = re.search(r"([\d.]+)\s*万盎司", oz[i])
        if v: out[f"{mm.group(1)}-{int(mm.group(2)):02d}"] = float(v.group(1))
    return out, BASE + x.group(1)

def recompute(d):
    mo = sorted(d["monthly"], key=lambda r: r["month"])
    for i, r in enumerate(mo):
        if r.get("holdings_t") is None and r.get("holdings_moz10k"): r["holdings_t"] = round(r["holdings_moz10k"] * T_PER_10K_OZ, 1)
    d["monthly"] = mo
    st = dict(d.get("stats") or {}); last = mo[-1]; adds = [r["tonnes_added"] for r in mo]
    yr = last["month"][:4]; ytd = [r["tonnes_added"] for r in mo if r["month"].startswith(yr)]
    prev_yr = str(int(yr) - 1); py = [r["tonnes_added"] for r in mo if r["month"].startswith(prev_yr)]
    streak = 0
    for a in reversed(adds):
        if a > 0: streak += 1
        else: break
    st.update({"latest_month": last["month"], "latest_added_t": last["tonnes_added"], "prior_month_added_t": adds[-2] if len(adds) > 1 else None,
               "holdings_t": last.get("holdings_t"), "streak_months": max(streak, st.get("streak_months", 0) if last["month"] == st.get("latest_month") else streak),
               f"ytd_{yr}_t": round(sum(ytd), 1), "avg_ytd_t": round(sum(ytd) / len(ytd), 1),
               "avg_last3_t": round(sum(adds[-3:]) / 3, 1), "avg_last6_t": round(sum(adds[-6:]) / 6, 1),
               "avg_last12_t": round(sum(adds[-12:]) / 12, 1), "sum_last12_t": round(sum(adds[-12:]), 1)})
    if len(py) == 12: st[f"year_{prev_yr}_t"] = round(sum(py), 1); st[f"avg_{prev_yr}_t"] = round(sum(py) / 12, 1)
    run = [r for r in mo if r["month"] >= "2024-11"]
    if run: st["current_run_since_2024_11"] = {"months": len(run), "total_t": round(sum(r["tonnes_added"] for r in run), 1), "avg_t": round(sum(r["tonnes_added"] for r in run) / len(run), 1)}
    d["stats"] = st; d["generated_at"] = datetime.now(PT).isoformat(timespec="seconds")
    return d

def add_months(d, vals, src):
    have = {r["month"]: r for r in d["monthly"]}; added = []
    for m in sorted(vals):
        if m in have and have[m].get("holdings_moz10k") == vals[m]: continue
        prev = max((r for r in d["monthly"] if r["month"] < m), key=lambda r: r["month"], default=None)
        if not prev or not prev.get("holdings_moz10k"): continue
        row = {"month": m, "tonnes_added": round((vals[m] - prev["holdings_moz10k"]) * T_PER_10K_OZ, 1), "holdings_moz10k": vals[m],
               "holdings_t": round(vals[m] * T_PER_10K_OZ, 1), "source": f"SAFE 持仓 {vals[m]:g}万盎司 − {prev['holdings_moz10k']:g}万盎司（{src}）"}
        d["monthly"] = [r for r in d["monthly"] if r["month"] != m] + [row]; added.append(row)
        d["monthly"].sort(key=lambda r: r["month"])
    return added

def save(d):
    with open(OUT + ".tmp", "w", encoding="utf-8") as f: json.dump(d, f, ensure_ascii=False, indent=2); f.write("\n")
    os.replace(OUT + ".tmp", OUT)
    if os.path.exists(XAU):
        x = json.load(open(XAU, encoding="utf-8")); s = d["stats"]; p = (x.setdefault("manual", {})).setdefault("pboc", {})
        yr = s["latest_month"][:4]
        p.update({"holdings_t": s["holdings_t"], "latest_month": s["latest_month"], "latest_added_t": s["latest_added_t"],
                  f"ytd_{yr}_add_t": s.get(f"ytd_{yr}_t"), "streak_months": s["streak_months"], "as_of": s["latest_month"]})
        with open(XAU + ".tmp", "w", encoding="utf-8") as f: json.dump(x, f, ensure_ascii=False, indent=2); f.write("\n")
        os.replace(XAU + ".tmp", XAU)

def main():
    d = json.load(open(OUT, encoding="utf-8"))
    if "--add" in sys.argv:
        i = sys.argv.index("--add"); m, v = sys.argv[i + 1], float(sys.argv[i + 2])
        added = add_months(d, {m: v}, "手动录入"); save(recompute(d)); print("PBOC_NEW (manual)", added); return 0
    today = date.today(); y, mth = (today.year, today.month - 1) if today.month > 1 else (today.year - 1, 12)
    due = f"{y}-{mth:02d}"; latest = (d.get("stats") or {}).get("latest_month") or ""
    if "--if-due" in sys.argv:
        if latest >= due: print(f"PBOC_UP_TO_DATE latest={latest}"); return 0
        if today.day < 8: print(f"PBOC_NOT_DUE latest={latest} due={due} (fetch from the 8th)"); return 0
    try:
        vals, url = fetch_year(y)
    except Exception as e:
        print(f"PBOC_DUE_FETCH_FAILED due={due} latest={latest}: {type(e).__name__}: {e} — use --add {due} <万盎司> from SAFE/press"); return 1
    added = add_months(d, vals, "SAFE 官方储备资产 xlsx")
    if "--check" in sys.argv:
        print("CHECK parsed", {k: vals[k] for k in sorted(vals)[-3:]}, "would add", added); return 0
    save(recompute(d))
    s = d["stats"]
    if added:
        print(f"PBOC_NEW {s['latest_month']} +{s['latest_added_t']}t（前月 {s['prior_month_added_t']}t，近6月均 {s['avg_last6_t']}t，连续 {s['streak_months']} 个月）持仓 {s['holdings_t']}t")
    else:
        print(f"PBOC_UP_TO_DATE latest={s['latest_month']} (SAFE has no newer month yet)")
    return 0

if __name__ == "__main__":
    sys.exit(main())

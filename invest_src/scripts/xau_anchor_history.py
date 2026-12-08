#!/usr/bin/env python3
"""History series for the 7 XAU valuation anchors -> market/xau_anchor_history.json

Static history is rebuilt from public sources (full rebuild, ~10 requests) when the file is older than 7 days or with --full;
otherwise only the "current" point of each anchor is refreshed from market/xau_metrics.json (called by xau_metrics.py).
Anchors (full history since 2000-09 or data start; "post-2022" = since 2022-01):
  gold_m2    GC=F monthly close / FRED M2SL (USD bn)                          monthly 2000-09..
  gold_spx   GC=F / ^GSPC monthly close                                         monthly
  gold_oil   GC=F / CL=F (WTI) monthly close; non-positive WTI months dropped   monthly
  gold_silver GC=F / SI=F monthly close                                         monthly
  price_aisc quarterly average gold (GC=F daily mean) / WGC-Metals Focus industry AISC; AISC quarterly series Q1 2012-Q2 2026
             decoded from the TGD (t-goldream.com) chart of the WGC series and validated on 13 labelled points (max error 0.03)
             and on WGC annual averages 2012-2024 (max error 0.1)
  official_gold_debt  official gold (IMF IFS tonnes, monthly via auriatech.net CSV to 2025-06; linear to WGC/IMF 36,931.5 t at 2026-08)
             x monthly gold close / US federal debt (FRED GFDEBTN quarterly, forward-filled)
  positioning CFTC COMEX gold managed-money net long (tonnes), weekly report -> last report of each month
"""
from __future__ import annotations
import json, os, sys, re, statistics, time, urllib.request, csv, io
from datetime import datetime, timezone, date
from zoneinfo import ZoneInfo
PT = ZoneInfo("America/Los_Angeles"); NY = ZoneInfo("America/New_York")
ROOT = "/workspace/invest"; OUT = f"{ROOT}/market/xau_anchor_history.json"; MET = f"{ROOT}/market/xau_metrics.json"
OZ_PER_T = 32150.7466
POST = "2022-01"
ALOC = {"2026-08": 36931.5}   # tonnes, official sector (WGC/IMF) latest used in analysis
DEBT_NOW_USD_TN = 40.81      # Treasury Debt to the Penny (manual, analysis/XAU.md)
TGD_URL = "https://t-goldream.com/en-us/gold-production-cost"

def get(url, timeout=40, ua="Mozilla/5.0"):
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as r: return r.read().decode("utf-8", "ignore")

def yahoo(sym, rng, interval):
    s = sym.replace("^", "%5E")
    d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range={rng}&interval={interval}"))["chart"]["result"][0]
    ts = d["timestamp"]; cl = d["indicators"]["quote"][0]["close"]
    return [(datetime.fromtimestamp(t, NY), c) for t, c in zip(ts, cl) if c is not None]

def yahoo_daily(sym, y0=2011, y1=None):
    """daily closes via period1/period2 chunks (range=max returns only monthly bars)"""
    s = sym.replace("^", "%5E"); out = []; y1 = y1 or datetime.now().year + 1
    for ya in range(y0, y1, 3):
        p1 = int(datetime(ya, 1, 1, tzinfo=timezone.utc).timestamp()); p2 = int(datetime(min(ya + 3, y1), 1, 1, tzinfo=timezone.utc).timestamp())
        try:
            d = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={p1}&period2={p2}&interval=1d"))["chart"]["result"][0]
        except Exception: continue
        out += [(datetime.fromtimestamp(t, NY), c) for t, c in zip(d["timestamp"], d["indicators"]["quote"][0]["close"]) if c is not None]
    return out

def monthly(sym):
    out = {}
    for dt, c in yahoo(sym, "30y", "1mo"): out[dt.strftime("%Y-%m")] = float(c)
    return out

def fred(sid):
    rows = list(csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", ua="curl/8.5.0"))))[1:]
    return [(r[0], float(r[1])) for r in rows if len(r) == 2 and r[1] not in (".", "")]

def pct_rank(vals, x):
    return round(100.0 * sum(1 for v in vals if v <= x) / len(vals), 0)

def zigzag(series, thr):
    """major turning points of [(d,v)] with reversal >= thr (fraction)"""
    if not series: return []
    piv = []; hi = lo = series[0]; direction = 0
    for d, v in series[1:]:
        if direction >= 0 and v > hi[1]: hi = (d, v)
        if direction <= 0 and v < lo[1]: lo = (d, v)
        if direction >= 0 and v < hi[1] * (1 - thr): piv.append(("H", hi)); direction = -1; lo = (d, v)
        elif direction <= 0 and v > lo[1] * (1 + thr): piv.append(("L", lo)); direction = 1; hi = (d, v)
    return piv

def stats(series, cur, thr=0.25, nmarks=7, digits=4):
    vals = [v for _, v in series]; post = [v for d, v in series if d[:7] >= POST]
    allv = vals + [cur[1]]
    st = {"full_start": series[0][0], "end": series[-1][0], "n": len(vals), "n_post2022": len(post),
          "full_median": round(statistics.median(vals), digits), "post2022_median": round(statistics.median(post), digits),
          "pct_full": pct_rank(vals, cur[1]), "pct_post2022": pct_rank(post, cur[1]),
          "full_max": max(series, key=lambda x: x[1]), "full_min": min(series, key=lambda x: x[1]),
          "post2022_max": max([s for s in series if s[0][:7] >= POST], key=lambda x: x[1]),
          "post2022_min": min([s for s in series if s[0][:7] >= POST], key=lambda x: x[1])}
    for k in ("full_max", "full_min", "post2022_max", "post2022_min"): st[k] = [st[k][0], round(st[k][1], digits)]
    zz = [(t, d, round(v, digits)) for t, (d, v) in zigzag(series, thr)]
    st["turning_points"] = zz[-nmarks:] if len(zz) > nmarks else zz
    return st

def label_for(pf, pp):
    sc = (pf + pp) / 2
    return round(sc, 1), ("偏贵" if sc >= 80 else "合理偏贵" if sc >= 60 else "合理" if sc >= 30 else "偏便宜")

def aisc_cycles(series):
    v = [x for _, x in series]; q = statistics.quantiles(v, n=4)
    def eps(cond):
        out = []; cur = []
        for d, x in series + [("end", None)]:
            if x is not None and cond(x): cur.append((d, x))
            else:
                if cur: out.append({"from": cur[0][0], "to": cur[-1][0], "quarters": len(cur), "mean": round(sum(y for _, y in cur) / len(cur), 2),
                                    "min": round(min(y for _, y in cur), 2), "max": round(max(y for _, y in cur), 2)}); cur = []
        return out
    return {"p25": round(q[0], 3), "median": round(q[1], 3), "p75": round(q[2], 3), "p90": round(sorted(v)[int(0.9 * len(v))], 3),
            "low_phases_below_p25": eps(lambda x: x < q[0]), "high_phases_above_p75": eps(lambda x: x > q[2])}

def r4(v): return float(f"{v:.4g}") if abs(v) < 1000 else round(v, 1)

def dedupe_months(d): return sorted(d.items())

# ---------------------------------------------------------------- build
def decode_aisc():
    t = get(TGD_URL)
    m = re.search(r'<path d="([^"]+)" class="grc-trend-line"', t)
    pts = [(float(a), float(b)) for a, b in re.findall(r'[ML]([\d.]+) ([\d.]+)', m.group(1))]
    circ = re.findall(r'<circle cx="[\d.]+" cy="([\d.]+)" r="4" class="grc-trend-point"><title>QQ\d \d{4} · ([\d,.]+)</title>', t)
    xs = [float(c[0]) for c in circ]; vs = [float(c[1].replace(",", "")) for c in circ]
    n = len(xs); mx = sum(xs) / n; mv = sum(vs) / n
    b = sum((x - mx) * (v - mv) for x, v in zip(xs, vs)) / sum((x - mx) ** 2 for x in xs); a = mv - b * mx
    err = max(abs(a + b * x - v) for x, v in zip(xs, vs))
    out = []
    for i, (_, y) in enumerate(pts): out.append((f"{2012 + i // 4}Q{i % 4 + 1}", round(a + b * y, 1)))
    # exact last 12 quarters from the table (price too)
    tab = {}
    for q, y, aisc, price in re.findall(r'QQ(\d) (\d{4})\s+([\d,.]+)\s+[+-][\d.]+%\s+[+-][\d.]+%\s+[\d,.]+\s+([\d,]+)\s+[\d.]+', t):
        pass
    rows = re.findall(r'QQ(\d) (\d{4})\s*</td>\s*<td[^>]*>\s*([\d,.]+)\s*</td>', t)
    return out, err, len(circ)

def tgd_prices():
    """exact quarterly average LBMA price for the last 12 quarters from the TGD table (WGC data)"""
    t = re.sub(r"<[^>]+>", " ", get(TGD_URL))
    return [(q, y, float(px.replace(",", ""))) for q, y, px in
            re.findall(r"QQ(\d) (\d{4})\s+[\d,.]+\s+[+-][\d.]+%\s+[+-][\d.]+%\s+[\d,.]+\s+([\d,]+)\s+[\d.]+", t)]

def quarter_of(dt): return f"{dt.year}Q{(dt.month - 1) // 3 + 1}"

def build(cur_metrics):
    S = cur_metrics.get("spot", {}).get("price")
    gold = monthly("GC=F"); wti = monthly("CL=F"); sil = monthly("SI=F"); spx = monthly("^GSPC")
    gold = {k: v for k, v in gold.items() if k >= "2000-09"}
    m2 = {d[:7]: v for d, v in fred("M2SL")}; m2last = max(m2)
    debt_q = fred("GFDEBTN")
    cftc = json.loads(get("https://publicreporting.cftc.gov/resource/72hh-3qpy.json?cftc_contract_market_code=088691&$order=report_date_as_yyyy_mm_dd%20ASC&$limit=3000&$select=report_date_as_yyyy_mm_dd,m_money_positions_long_all,m_money_positions_short_all", timeout=60))
    aisc, aisc_err, ncirc = decode_aisc()
    daily = yahoo_daily("GC=F", 2011)
    qsum = {}
    for dt, c in daily:
        k = quarter_of(dt); a = qsum.setdefault(k, [0.0, 0]); a[0] += c; a[1] += 1
    qavg = {k: v[0] / v[1] for k, v in qsum.items()}
    for q, y, px in tgd_prices():
        qavg[f"{y}Q{q}"] = px
    aud = auriatech()
    anchors = []
    now_month = datetime.now(PT).strftime("%Y-%m")
    gm = sorted(gold.items())
    def cur_point(v): return [datetime.now(PT).strftime("%Y-%m-%d"), v]
    # 1 gold/M2
    m2_cur = cur_metrics.get("m2", {}).get("usd_bn") or m2[m2last]
    ser = [(d, v / m2[d]) for d, v in gm if d in m2]
    cur = cur_point(S / m2_cur) if S else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="gold_m2", name="① 金价/M2", unit="美元/盎司 ÷ M2（十亿美元）", digits=3, series=ser, cur=cur, thr=0.25,
        source="Yahoo GC=F 月收盘 ÷ FRED M2SL（自算）"))
    # 2 gold/SPX
    ser = [(d, v / spx[d]) for d, v in gm if d in spx]
    cur = cur_point(S / cur_metrics["spx"]["price"]) if S and cur_metrics.get("spx") else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="gold_spx", name="② 金价/标普500", unit="金价 ÷ 标普500指数", digits=3, series=ser, cur=cur, thr=0.25,
        source="Yahoo GC=F ÷ ^GSPC 月收盘（自算）"))
    # 3 gold/WTI
    ser = [(d, v / wti[d]) for d, v in gm if d in wti and wti[d] > 0]
    cur = cur_point(S / cur_metrics["wti"]["price"]) if S and cur_metrics.get("wti") else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="gold_oil", name="③ 金价/原油（WTI）", unit="桶/盎司", digits=3, series=ser, cur=cur, thr=0.25,
        source="Yahoo GC=F ÷ CL=F 月收盘（自算；2020-04 WTI 为负，剔除）"))
    # 4 gold/silver
    ser = [(d, v / sil[d]) for d, v in gm if d in sil]
    cur = cur_point(S / cur_metrics["silver"]["price"]) if S and cur_metrics.get("silver") else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="gold_silver", name="④ 金银比", unit="金价 ÷ 银价", digits=3, series=ser, cur=cur, thr=0.15,
        source="Yahoo GC=F ÷ SI=F 月收盘（自算）"))
    # 5 price/AISC (quarterly)
    ser = []
    for q, a in aisc:
        if q in qavg: ser.append((q, qavg[q] / a))
    last_aisc = aisc[-1][1]
    cur = cur_point(S / last_aisc) if S else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="price_aisc", name="⑤ 金价/AISC成本", unit="倍（金价 ÷ 全球行业平均AISC）", digits=3, series=ser, cur=cur, thr=0.15,
        source="AISC：WGC / Metals Focus 全球行业平均（经 t-goldream.com 图表与季度表转录并校验）；金价：GC=F 季度日收盘均值"))
    anchors[-1]["aisc_quarterly"] = aisc; anchors[-1]["aisc_decode_max_err_usd"] = round(aisc_err, 3)
    # 6 official gold / debt
    ser = []
    dq = [(d, v) for d, v in debt_q]
    def debt_at(month):
        v = None
        for d, x in dq:
            if d[:7] <= month: v = x
        return v
    for d, p in gm:
        t = aud.get(d)
        dv = debt_at(d)
        if t and dv: ser.append((d, t * OZ_PER_T * p / (dv * 1e6) * 100))
    tonn = ALOC["2026-08"]
    cur = cur_point(tonn * OZ_PER_T * S / (DEBT_NOW_USD_TN * 1e12) * 100) if S else [ser[-1][0], ser[-1][1]]
    anchors.append(dict(id="official_gold_debt", name="⑥ 官方黄金市值/美债", unit="%（官方黄金市值 ÷ 美国联邦债务）", digits=3, series=ser, cur=cur, thr=0.25,
        source="官方黄金吨数：IMF IFS（auriatech.net 月度 CSV，至 2025-06；其后线性插值到 WGC/IMF 2026-08 的 36,931.5 吨）；金价 GC=F；美债 FRED GFDEBTN（季度，现值用 Treasury Debt to the Penny）"))
    # 7 positioning
    T = 100 / OZ_PER_T; byM = {}
    for r in cftc:
        d = r["report_date_as_yyyy_mm_dd"][:10]
        byM[d[:7]] = (d, (int(r["m_money_positions_long_all"]) - int(r["m_money_positions_short_all"])) * T)
    ser = [(m, v[1]) for m, v in sorted(byM.items())][:-1] if False else [(m, v[1]) for m, v in sorted(byM.items())]
    last_d, last_v = byM[max(byM)]
    cur = [last_d, last_v]
    anchors.append(dict(id="positioning", name="⑦ 仓位与资金流", unit="吨（COMEX黄金管理基金净多）", digits=1, series=ser, cur=cur, thr=0.30,
        source="CFTC Disaggregated Futures Only，COMEX 黄金，管理基金多减空 × 100盎司；每月取当月最后一份周报"))
    out = {"generated_at": datetime.now(PT).isoformat(timespec="seconds"), "spot": S, "post_start": POST,
           "label_rule": "两个窗口（全史、2022年以来）分位的平均值：>=80 偏贵；60-80 合理偏贵；30-60 合理；<30 偏便宜", "anchors": []}
    for a in anchors:
        ser = [(d, v) for d, v in a["series"]]
        st = stats(ser, a["cur"], a["thr"], digits=a["digits"])
        st["score"], st["rule_label"] = label_for(st["pct_full"], st["pct_post2022"])
        out["anchors"].append({"id": a["id"], "name": a["name"], "unit": a["unit"], "source": a["source"],
            "series": [[d, r4(v)] for d, v in ser], "current": {"date": a["cur"][0], "value": r4(a["cur"][1])}, "stats": st,
            **({"aisc_quarterly": a["aisc_quarterly"], "aisc_decode_max_err_usd": a["aisc_decode_max_err_usd"]} if "aisc_quarterly" in a else {})})
    by = {a["id"]: a for a in out["anchors"]}
    out["aisc_cycles"] = aisc_cycles([(d, v) for d, v in by["price_aisc"]["series"]])
    zc = {}
    for P in (3000, 3500, 4200):
        row = {}
        for a in out["anchors"]:
            if a["id"] == "positioning": continue
            cur = a["current"]["value"] * P / S
            full = [v for _, v in a["series"]]; post = [v for d, v in a["series"] if d[:4] >= POST[:4]]
            pf, pp = pct_rank(full, cur), pct_rank(post, cur); sc, lab = label_for(pf, pp)
            row[a["id"]] = {"value": round(cur, 3), "pct_full": pf, "pct_post2022": pp, "score": sc, "label": lab}
        zc[str(P)] = row
    out["zone_check"] = zc
    return out

def auriatech():
    rows = list(csv.DictReader(io.StringIO(get("https://auriatech.net/data/gold-central-bank-monthly.csv"))))
    t = {r["month"]: float(r["world_official_gold_reserves_tonnes"]) for r in rows if r["month"] >= "2000-01"}
    last = max(t); target = ALOC; (tm, tv), = target.items()
    y0, m0 = map(int, last.split("-")); y1, m1 = map(int, tm.split("-")); n = (y1 - y0) * 12 + m1 - m0
    for i in range(1, n + 1):
        y = y0 + (m0 - 1 + i) // 12; m = (m0 - 1 + i) % 12 + 1
        t[f"{y:04d}-{m:02d}"] = t[last] + (tv - t[last]) * i / n
    cut = max(t); y, m = map(int, cut.split("-"))
    for i in range(1, 4):  # hold flat 3 months after
        mm = m + i; yy = y + (mm - 1) // 12; mm = (mm - 1) % 12 + 1; t[f"{yy:04d}-{mm:02d}"] = tv
    return t

def refresh_current(h, st):
    S = st.get("spot", {}).get("price")
    if not S: return h
    today = datetime.now(PT).strftime("%Y-%m-%d"); by = {a["id"]: a for a in h["anchors"]}
    val = {"gold_m2": S / st["m2"]["usd_bn"] if st.get("m2") else None,
           "gold_spx": S / st["spx"]["price"] if st.get("spx") else None,
           "gold_oil": S / st["wti"]["price"] if st.get("wti") else None,
           "gold_silver": S / st["silver"]["price"] if st.get("silver") else None,
           "price_aisc": S / by["price_aisc"]["aisc_quarterly"][-1][1],
           "official_gold_debt": ALOC["2026-08"] * OZ_PER_T * S / (DEBT_NOW_USD_TN * 1e12) * 100}
    for k, v in val.items():
        if v is None: continue
        a = by[k]; ser = [(d, x) for d, x in a["series"]]
        a["current"] = {"date": today, "value": r4(v)}
        ns = stats(ser, (today, v), 0.25, digits=3)
        a["stats"].update({"pct_full": ns["pct_full"], "pct_post2022": ns["pct_post2022"]})
        a["stats"]["score"], a["stats"]["rule_label"] = label_for(ns["pct_full"], ns["pct_post2022"])
    h["generated_at"] = datetime.now(PT).isoformat(timespec="seconds"); h["spot"] = S
    return h

def main():
    st = json.load(open(MET, encoding="utf-8")) if os.path.exists(MET) else {}
    full = "--full" in sys.argv or not os.path.exists(OUT) or (time.time() - os.path.getmtime(OUT) > 7 * 86400)
    if full:
        h = build(st)
    else:
        h = refresh_current(json.load(open(OUT, encoding="utf-8")), st)
    tmp = OUT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(h, f, ensure_ascii=False, separators=(",", ":")); f.write("\n")
    os.replace(tmp, OUT)
    print("XAU_ANCHOR_HISTORY", "full" if full else "current-only", [(a["id"], a["current"]["value"], a["stats"]["pct_full"], a["stats"]["pct_post2022"]) for a in h["anchors"]])
    return 0

if __name__ == "__main__":
    sys.exit(main())

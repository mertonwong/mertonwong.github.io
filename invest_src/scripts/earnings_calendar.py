#!/usr/bin/env python3
"""Watchlist earnings calendar + named-node ledger check (added 2026-11-09 weekly audit, CRCL/QCOM miss).

Usage: python3 scripts/earnings_calendar.py [--back 5] [--fwd 10]
- Pulls Nasdaq's public earnings calendar day by day for US watchlist tickers.
- Writes market/earnings_calendar.json  {as_of, upcoming:[{ticker,date,time}], recent:[...]}.
- NODE CHECK: for every watchlist ticker that reported in the last --back days, verifies
  analysis/<T>.md header「最近分析更新」 date >= report date. Prints `NODE_MISS` lines otherwise.
  Polls/pre-open must re-underwrite analysis/<T>.md (not just the card) for each NODE_MISS.
HK/KR/A-share and crypto are not on Nasdaq — set `next_earnings_date` (ISO YYYY-MM-DD) in
watchlist/<T>.json (plus exact dates in analysis §4); those manual dates join upcoming/recent
with "time": "manual" (added 2026-11-16 with 300750.SZ onboarding).
"""
import json, glob, os, re, sys, time, urllib.request, datetime as dt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
back = int(args[args.index('--back')+1]) if '--back' in args else 5
fwd = int(args[args.index('--fwd')+1]) if '--fwd' in args else 10
tick = set()
for f in glob.glob(f'{ROOT}/watchlist/*.json'):
    t = os.path.basename(f)[:-5]
    if t == 'TEMPLATE' or '.' in t and t != 'BRK.B' or t in ('BTC', 'HYPE', 'XAU'): continue
    tick.add(t)
alias = {'BRK.B': 'BRK/B'}
today = dt.date.today()
def day(d):
    u = f'https://api.nasdaq.com/api/calendar/earnings?date={d.isoformat()}'
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    for _ in range(2):
        try:
            return (json.load(urllib.request.urlopen(req, timeout=15)).get('data') or {}).get('rows') or []
        except Exception:
            time.sleep(1)
    return None
up, rec, fail = [], [], []
for off in range(-back, fwd+1):
    d = today + dt.timedelta(days=off)
    if d.weekday() >= 5: continue
    rows = day(d)
    if rows is None: fail.append(d.isoformat()); continue
    for r in rows:
        s = r.get('symbol')
        for t in tick:
            if s == alias.get(t, t):
                item = {'ticker': t, 'date': d.isoformat(), 'time': r.get('time')}
                (rec if d < today else up).append(item)
# manual ledger: non-US names carry next_earnings_date in their watchlist JSON
for f in glob.glob(f'{ROOT}/watchlist/*.json'):
    t = os.path.basename(f)[:-5]
    # 2026-12-14 audit: US names also honour next_earnings_date when the Nasdaq API misses them (SNPS 12/8 absent from API rows)
    if t in tick and any(x['ticker'] == t for x in rec + up): continue
    try:
        nd = (json.load(open(f)).get('next_earnings_date') or '')[:10]
        d = dt.date.fromisoformat(nd)
    except Exception:
        continue
    if -back <= (d - today).days <= fwd:
        (rec if d < today else up).append({'ticker': t, 'date': d.isoformat(), 'time': 'manual'})
# named non-earnings nodes (2026-12-14 audit, MSTR Nasdaq-100 12/11 missed): watchlist JSON "named_nodes": [{"date":"YYYY-MM-DD","label":"..."}]
# covers index reconstitutions, hearings, regulatory votes, upstream earnings; NODE_MISS if analysis header predates the node once it has passed
for f in glob.glob(f'{ROOT}/watchlist/*.json'):
    t = os.path.basename(f)[:-5]
    try: nodes = json.load(open(f)).get('named_nodes') or []
    except Exception: continue
    for n in nodes:
        try: d = dt.date.fromisoformat(str(n.get('date', ''))[:10])
        except Exception: continue
        if -back <= (d - today).days <= fwd:
            (rec if d < today else up).append({'ticker': t, 'date': d.isoformat(), 'time': 'node:' + str(n.get('label', ''))})
json.dump({'as_of': dt.datetime.now().isoformat(timespec='minutes'), 'upcoming': up, 'recent': rec, 'failed_days': fail},
          open(f'{ROOT}/market/earnings_calendar.json', 'w'), ensure_ascii=False, indent=1)
for i in up: print('UPCOMING', i['ticker'], i['date'], i['time'])
for i in rec:
    a = f"{ROOT}/analysis/{i['ticker']}.md"
    txt = open(a).read() if os.path.exists(a) else ''
    m = re.search(r'最近分析更新\*{0,2}:?\s*`?(\d{4}-\d{2}-\d{2})', txt)
    hd = m.group(1) if m else '?'
    ok = hd != '?' and hd >= i['date']
    print('NODE_OK' if ok else 'NODE_MISS', i['ticker'], 'reported', i['date'], 'analysis header', hd)
if fail: print('FAILED_DAYS', fail)

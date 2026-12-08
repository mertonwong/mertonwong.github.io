#!/usr/bin/env python3
"""Also: [重写触发: 价<X] tags in analysis files. Weekly-audit mechanical method scan: B≈raw street low, B=街低 text, deep A breach, open debt, ledger drift, unfilled call checkpoints."""
import json,glob,os,re,datetime
root='/workspace/invest'
try: asia=json.load(open(f'{root}/market/asia_street_band_check.json'))
except (OSError, ValueError): asia={}
asia=asia.get('tickers', asia) if isinstance(asia,dict) else {}
for f in sorted(glob.glob(f'{root}/watchlist/*.json')):
    t=os.path.basename(f)[:-5]
    if t.upper()=='TEMPLATE': continue
    d=json.load(open(f)); B=d.get('target_b') or d.get('target_buy'); A=d.get('target_a')
    short=d.get('watch_mode')=='short_monitor'   # MSTR: display-only short watch, no A/B, never alerts
    if short: A=B=None
    if d.get('no_value_line'): A=None             # XAU: no value line A; only B (drawdown line) is checked
    px=d.get('last_price'); sl=d.get('street_pt_low'); la=d.get('last_analysis_at') or ''
    ap=f'{root}/analysis/{t}.md'; a=open(ap).read() if os.path.exists(ap) else ''
    flags=[]
    if B and sl and abs(B-sl)/B<0.03: flags.append(f'B≈street_low {B}/{sl}')
    if re.search(r'B\s*(?:=|取|≈)\s*街低|B 取街低',a): flags.append('text B=街低')
    if A and px and px<A*0.9: flags.append(f'px {px} >10% below A {A}')
    if A and px and sl and px<=A and px<sl: flags.append('≤A and below whole street band')
    notes=d.get('notes') or ''
    if 'METHOD DEBT' in notes:
        tail=notes.split('METHOD DEBT')[-1]
        if not re.search(r'CLOSED|关闭', tail): flags.append('open METHOD DEBT note')
    # text B=街低 is stale if a later section says it was re-derived/closed
    if 'text B=街低' in flags and re.search(r'关闭[^\n]{0,20}(街低|方法债)|独立核验|按峰值纪律重导|中周期口径重导', a):
        flags.remove('text B=街低')
    # ledger drift: card last_analysis_at vs analysis header date
    m=re.search(r'最近分析更新\*{0,2}:?\s*`?(\d{4}-\d{2}-\d{2})', a)
    if m and la[:10] and m.group(1)!=la[:10]:
        try:
            gap=abs((datetime.date.fromisoformat(m.group(1))-datetime.date.fromisoformat(la[:10])).days)
            if gap>1: flags.append(f'ledger drift card {la[:10]} vs md {m.group(1)}')
        except ValueError: pass
    # half-done node: header promises a call/checkpoint backfill that never happened
    if m and re.search(r'最近分析更新[^\n]*(尚待|待补|待电话会)', a): flags.append('unfilled call checkpoint in header')
    # named rewrite triggers (2026-11-16): analysis tag [重写触发: 价<X] ; price below X means the written rewrite condition fired
    for mt in re.finditer(r'\[重写触发[:：]\s*价\s*[<≤]\s*([\d,\.]+)[^\]]*\]',a):
        x=float(mt.group(1).replace(',',''))
        if px and px<x: flags.append(f'TRIG_HIT px {px} < rewrite trigger {x} — rewrite analysis the same trading day, then lower/clear the tag')
    # A-breach scan (2026-11-23): alert price below A after the last analysis rewrite = A was breached without an A re-check
    lap=d.get('last_alert_price'); laa=d.get('last_alerted_at') or ''
    if A and lap and lap<A and laa>la and la:
        flags.append(f'A_BREACH_NO_RECHECK alert px {lap} < A {A} at {laa[:16]} after analysis {la[:16]} — write a dated A re-check (rewrite or "A holds because X") within 1 trading day')
    # stale analysis (2026-12-07 audit): md not re-underwritten for >28 days
    try:
        if la and (datetime.date.today()-datetime.date.fromisoformat(la[:10])).days>28: flags.append(f'STALE_ANALYSIS last_analysis_at {la[:10]} >28 days')
    except ValueError: pass
    # Asia street band (2026-12-07 audit): HK/KR/A names need a manual band check every 14 days
    if re.search(r'\.(HK|KS|KQ|SS|SZ)$', t):
        chk=asia.get(t) or {}; ca=(chk.get('checked_at') if isinstance(chk,dict) else str(chk)) or ''
        try: age=(datetime.date.today()-datetime.date.fromisoformat(ca[:10])).days
        except ValueError: age=None
        if age is None or age>14: flags.append(f'ASIA_BAND_STALE last manual band check {ca[:10] or "never recorded"} (record in market/asia_street_band_check.json)')
    if short: flags=[x for x in flags if x.startswith('STALE_ANALYSIS') or x.startswith('ledger drift')]
    if flags: print(f'{t:10s} la={la[:10]} | '+'; '.join(flags))

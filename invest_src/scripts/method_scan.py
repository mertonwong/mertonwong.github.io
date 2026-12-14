#!/usr/bin/env python3
"""Also: [重写触发: 价<X] tags in analysis files. Weekly-audit mechanical method scan: B≈raw street low, B=街低 text, deep A breach, open debt, ledger drift, unfilled call checkpoints, SECTION_LAG, IN_A_ZONE_STALE, STALE_DEDUPE_BASELINE (2026-12-14)."""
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
    # section lag (2026-12-14 audit): a newer dated section was appended but header/card ledger not moved (NVDA/NBIS/SPCX/TSLA)
    secs=re.findall(r'^#{2,3} .*?(\d{4}-\d{2}-\d{2})',a,re.M)
    if m and secs and max(secs)>m.group(1): flags.append(f'SECTION_LAG newest section {max(secs)} > header {m.group(1)} — move header + card last_analysis_at')
    # in-A-zone stale (2026-12-14 audit, CRCL): price ≤A but dedupe suppressed alerts, so A_BREACH never fired; ≤A for >7 days without a dated section
    try:
        if A and px and px<=A and la and (datetime.date.today()-datetime.date.fromisoformat(la[:10])).days>7:
            flags.append(f'IN_A_ZONE_STALE px {px} ≤ A {A}, analysis {la[:10]} >7 days — write a dated "A holds because X" with the latest non-price anchor')
    except ValueError: pass
    # dedupe baseline from before alert eligibility (2026-12-14 audit, PDD 12/10): exclusion lifted / new watch → old last_alert_price must not suppress
    es=d.get('alert_eligible_since') or ''
    if es and B and px and px<=B and (d.get('last_alerted_at') or '')<es:
        flags.append(f'STALE_DEDUPE_BASELINE px {px} ≤ B {B} but last alert {(d.get("last_alerted_at") or "none")[:10]} predates eligibility {es[:10]} — send entry alert')
    # card text carrying old A/B numbers (2026-12-14 audit, PDD thesis still "A82/B92" after 11/19 node moved to 79/88)
    for fld in ('thesis','analysis_summary','latest_verdict'):
        for mm in re.finditer(r'A\s*\$?([\d,\.]+)\s*/\s*B\s*\$?([\d,\.]+)', d.get(fld) or ''):
            try: ca,cb=float(mm.group(1).replace(',','').rstrip('.')),float(mm.group(2).replace(',','').rstrip('.'))
            except ValueError: continue
            if A and B and (abs(ca-A)>0.01*A or abs(cb-B)>0.01*B): flags.append(f'CARD_AB_STALE {fld} says A{mm.group(1)}/B{mm.group(2)} vs current A{A}/B{B}')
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

#!/usr/bin/env python3
"""Sync analysis/*.md「华尔街目标」table row (low – high, 均 avg) to the watchlist card street band.
Usage: sync_street_row.py [--apply]. Prints drift (>1%) per ticker; --apply rewrites the row, keeps trailing notes."""
import json,glob,re,sys
apply='--apply' in sys.argv
num=r'(\d[\d,]*\.?\d*)'
def f(x,like):
    s=like
    big=',' in s or x>=1000
    v=int(round(x)) if (float(like.replace(',',''))>=100 or x>=100) else round(x,2)
    return f"{v:,}" if big else str(v)
n=0
for c in sorted(glob.glob('watchlist/*.json')):
    t=c.split('/')[-1][:-5]; d=json.load(open(c))
    lo,hi,av=d.get('street_pt_low'),d.get('street_pt_high'),d.get('street_pt_avg')
    if None in (lo,hi,av): continue
    p=f'analysis/{t}.md'
    try:lines=open(p).read().split('\n')
    except: continue
    for i,l in enumerate(lines):
        if not l.startswith('| 华尔街'): continue
        m=re.search(num+r'(\s*[–-]\s*[^\d]{0,4})'+num,l.split('|')[2])
        if not m: break
        a,b=float(m.group(1).replace(',','')),float(m.group(3).replace(',',''))
        ma=re.search(r'均\s*~?[^\d]{0,4}'+num,l)
        avg=float(ma.group(1).replace(',','')) if ma else None
        drift=abs(a-lo)/lo>0.01 or abs(b-hi)/hi>0.01 or (avg and abs(avg-av)/av>0.01)
        if drift:
            n+=1; print(f'DRIFT {t}: row {a}-{b} avg {avg} | card {lo}-{hi} avg {av}')
            if apply:
                cell=l.split('|')[2]
                cell=re.sub(num+r'(\s*[–-]\s*[^\d]{0,4})'+num,lambda m:f(lo,m.group(1))+m.group(2)+f(hi,m.group(3)),cell,count=1)
                if ma: cell=re.sub(r'(均\s*~?[^\d]{0,4})'+num,lambda m:m.group(1)+f(av,m.group(2)),cell,count=1)
                parts=l.split('|');parts[2]=cell;lines[i]='|'.join(parts)
        break
    if apply: open(p,'w').write('\n'.join(lines))
print('drift count',n)

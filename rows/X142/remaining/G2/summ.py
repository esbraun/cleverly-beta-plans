import json, statistics as st
rows=[json.loads(l) for l in open('cells.jsonl') if l.startswith('{')]
for r in [x for x in rows if x['mode']=='mem']:
    pass
mem={}
for x in rows:
    if x['mode']=='mem': mem[(x['r']['n'],x['r']['p'],x['side'])]=x['r']
for (n,p,s) in sorted(k for k in mem if k[2]=='base'):
    b,h=mem[(n,p,'base')],mem[(n,p,'head')]
    print(f"mem {n}x{p}: peak {b['peak_designs']:.2f} -> {h['peak_designs']:.2f}; stat rel diff {abs(h['stat']-b['stat'])/b['stat']:.1e}; pvalue same {h['pvalue']==b['pvalue']}; local p same {[a[1] for a in h['local']]==[a[1] for a in b['local']]}")
per={s:{} for s in ('base','head')}
for x in rows:
    if x['mode']=='draw': per[x['side']].setdefault(x['run'],{})[x['r']['draws']]=x['r']['wall']
pd={s:{r:(v[41]-v[1])/40 for r,v in per[s].items()} for s in per}
ratios=[pd['base'][r]/pd['head'][r] for r in sorted(pd['base'])]
print('per-draw 100k x 100 base s',[round(pd['base'][r],3) for r in sorted(pd['base'])],'head s',[round(pd['head'][r],3) for r in sorted(pd['head'])])
print('speedup base/head',[round(x,2) for x in ratios],'median',round(st.median(ratios),2),'min',round(min(ratios),2),'max',round(max(ratios),2))
sm={s:{x['run']:x['r']['wall'] for x in rows if x['mode']=='small' and x['side']==s} for s in ('base','head')}
rr=[sm['head'][r]/sm['base'][r] for r in sorted(sm['base'])]
print('small 10k x 20 199 draws head/base',[round(x,2) for x in rr],'median',round(st.median(rr),2),'base median s',round(st.median(sm['base'].values()),2))

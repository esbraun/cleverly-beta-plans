import json, statistics as st
rows=[json.loads(l) for l in open('kernel.jsonl') if l.startswith('{')]
cells=sorted({(r['r']['n'],r['r']['p']) for r in rows})
for c in cells:
    m={r['side']:r['r'] for r in rows if r['mode']=='mem' and (r['r']['n'],r['r']['p'])==c}
    t={s:{r['run']:r['r']['wall'] for r in rows if r['mode']=='time' and r['side']==s and (r['r']['n'],r['r']['p'])==c} for s in ('base','head')}
    ratios=[t['head'][k]/t['base'][k] for k in sorted(t['base'])]
    same=all(r['r']['coef_sum']==m['base']['coef_sum'] for r in rows if (r['r']['n'],r['r']['p'])==c)
    print(c,'peak',round(m['base']['peak_designs'],2),'->',round(m['head']['peak_designs'],2),'ratios',[round(x,2) for x in ratios],'median',round(st.median(ratios),2),'min',round(min(ratios),2),'max',round(max(ratios),2),'base med s',round(st.median(t['base'].values()),3),'same',same)

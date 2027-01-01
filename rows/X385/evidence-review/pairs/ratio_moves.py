import json,glob,collections,statistics as s
import pandas as pd
t=collections.Counter()
b=pd.read_parquet('tests/canonical/policy_ratio_interval/rows.parquet'); b=b.drop_duplicates(['cell','index']).set_index(['cell','index']).sort_index()
B={k:(l,c,n) for k,l,c,n in zip(b.index,b.lost,b.covered,b.length)}
L=collections.defaultdict(list); lost=collections.defaultdict(list)
for f in sorted(glob.glob('readings/ratio-*.jsonl')):
    for l in open(f):
        _,c,i,v=json.loads(l); ol,oc,on=B[c,i]
        t[c,'read']+=1; t[c,'hit']+=v['hit']>0
        if v['lost'] and not ol: lost[c].append((i,int(oc),v['hit']))
        if not v['lost'] and not ol:
            r=v['length']/on
            if v['hit']: L[c].append(r); t[c,'cover gained']+=v['covered']>oc; t[c,'cover dropped']+=v['covered']<oc
            elif abs(r-1)>1e-8: t[c,'moved without hit']+=1
for c in sorted({k[0] for k in t}):
    x=sorted(L[c]); y=lost[c]
    print(c,{k[1]:v for k,v in t.items() if k[0]==c},'length of hits min med max',[round(z,4) for z in (x[0],s.median(x),x[-1])] if x else None,'lost',len(y),'had covered',sum(k[1] for k in y))

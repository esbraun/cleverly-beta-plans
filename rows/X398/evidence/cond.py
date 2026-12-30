import json,pandas as pd
from tests.diagnostics.x337_outcome_floor import screen as S
L=S._held('learned-rule-fold-covariance').loops[1]
bad={}
for f in('lr500','lr2000'):
    for l in open(f'/tmp/x337p/{f}.jsonl'):
        r=json.loads(l)
        k=L.keys[r['i']]; bad.setdefault(k[0],[[],[]])[bool(r['error'])].append(int(k[1]))
print({k:(len(v[1]),len(v[0])+len(v[1])) for k,v in bad.items()})
d=pd.read_parquet('tests/canonical/learned_rule_fold_covariance/property-replicates.parquet')
d['set']=d.cell.str.split('__').str[0]
for s,(ok,b) in bad.items():
    if not b: continue
    x=d[(d.set==s)&d.replicate.isin(b)]; y=d[(d.set==s)&d.replicate.isin(ok)]
    for c in x.cell.unique():
        a,q=x[x.cell==c],y[y.cell==c]; print(s,c,x.property.iloc[0],'withheld cov %.3f n%d'%(a.covered.mean(),len(a)),'shown cov %.4f'%q.covered.mean(),'se %.4f/%.4f'%(a.std_error.mean(),q.std_error.mean()))

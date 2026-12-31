"""Final denominators. Candidate CSVs are deliberately left unchanged."""
from pathlib import Path
import pandas as pd
import numpy as np
import ast
from summarize import fmt,root
bad={}
for f in ['pairs.out','audit.out']:
    for row in (root/f).read_text().splitlines():
        key,n,why=row.split(' ',2)
        bad[key]=dict(ast.literal_eval(why))
        assert set(bad[key].values())<={'separated_score_plugin'}
bad['alllevels']={}  # paired causes already removed in alllevels.py
for route in ['rule','shared','latethree','alllevels','fold','weighted','longfold','one','cancel','dynamic2','dynamic3','two','visits','iterated','hazard','stresstwo','stressvisits']:
    if route not in bad:
        print(route,'pending')
        continue
    if not route.startswith('stress'):
        a=pd.read_csv(root/(route+'-0.csv'))
        assert len(a)>=1000 and a.keep.all()
        err=a.psi-a.get('t',0)
        print(route,'ordinary',fmt(a),'mean SE / SD',round(a.se.mean(),7),round(err.std(),7),round(a.se.mean()/err.std(),4))
    b=pd.read_csv(root/(route+'-1.csv'))
    assert len(b)==1000
    ok=b[(b.keep==1)&~b.i.isin(bad[route])]
    hit=ok[ok.hit==1]
    clean=ok[ok.clean==1]
    if route in ['rule','shared']:
        late=pd.read_csv(root/('late'+route+'-1.csv'))
        assert late.loc[hit.index].agree.all()
    if 'agree' in hit: assert hit.agree.all()
    print(route,'thin shown',fmt(ok),'clean',fmt(clean),'level',fmt(hit),'paid',sum(hit.reason=='paid'),'competing',len(bad[route]) if route!='alllevels' else int(sum(b.reason=='separated_score_plugin')),'gap',sum(b.reason=='gap'))
    if len(hit) and hit.cover.all():print('all-hit exact 95% lower',round(.025**(1/len(hit)),4))


d=pd.read_csv(root/'foldstress.out',sep=' ',names=['i','hit','keep','cover','reason','psi'])
print('additional fold stress',fmt(d[d.keep==1]),'restored',fmt(d[(d.hit==1)&(d.keep==1)]))

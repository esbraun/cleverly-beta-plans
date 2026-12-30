from dataclasses import astuple
from collections import Counter
import measure as m, pandas as pd
from cleverly import _inference_status as I, _longitudinal_floors as L, _support_rows as R
def name(d):
 d=astuple(d)
 return f"k{d[0]}_l{'c' if d[1]=='continuous' else d[1]}_{d[2]}_{d[3]}"
T=I.LONGITUDINAL_ESTIMAND_FLOORS
allkeys={(a,name(d),k):v for (a,d,k),v in T.items() if not k.startswith('msm')}
assert allkeys=={(r.family,r.design,r.kind):r.ship for r in m.shipped().itertuples()}
low={q:v for q,v in allkeys.items() if v<40}
shared={q:v for q,v in low.items() if q[2].startswith(('rule','stochastic'))}
x=pd.read_csv('../plans/rows/X385/probes/rev4/entries.csv')
assert shared=={(r.family,r.design,r.kind):r.shipped for r in x.itertuples() if not r.kind.startswith('msm')}
print(len(allkeys),len(low),len(set(q[1] for q in low)),Counter((q[1].split('_')[-1]=='end',q in shared) for q in low))
print(Counter(q[2] for q in low),Counter((r.queued,r.design.endswith('end'),r.kind.startswith('msm')) for r in x.itertuples()))
print({k:v for k,v in R.CLUSTER_COUNTS.items() if v<40})
m.ONLY_SUPPORTED=True
print(m.entries())
t=pd.read_csv(m.D/'property-timing.csv')
cost=t.groupby(['design','sizes','clusters']).cpu_seconds.sum()
print(len(m.keys()),cost.loc[m.keys()].sum()/3600, cost.loc[m.keys()].sum()*.54/3600)
L.ENTRY_RAISES=(*L.ENTRY_RAISES,*[(a,astuple(d),k,40) for (a,d,k),v in T.items() if (a,name(d),k) in low and astuple(d)[3]!='end'])
print('model inheritance',Counter((k,v<40,I._model_floor(a,astuple(d),k,v)) for (a,d,k),v in T.items() if k.startswith('msm') and astuple(d)[3]!='end' and k=='msm_identity'))
print('other changes',sum(I._model_floor(a,astuple(d),k,v)!=v for (a,d,k),v in T.items() if k.startswith('msm') and (k!='msm_identity' or astuple(d)[3]=='end')))
print([x for x in dir(R) if 'ROW' in x])

import pandas as pd, numpy as np, sys
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
tr=_law5.truth()
d=pd.concat([pd.read_csv(f'/tmp/x164/a1pilot/fits-n{n}-291000-291199.csv') for n in (2000,32000)])
h=d[(d.est=='SDR')].copy(); h['truth']=h.estimand.map(tr); h['cov']=(h.lo<=h.truth)&(h.truth<=h.hi)
def f(x):
    return pd.Series(dict(cov=x['cov'].mean(),ratio=x.se.mean()/x.psi.std(),kish=x.kish.median(),relsd=x.variance_rel_sd.median(),warned=x.warned.mean()))
o=h.groupby(['arm','estimand','n','horizon']).apply(f).reset_index()
o['reg']=o.estimand.str.extract(r'\[(\w+)')
pd.set_option('display.width',250)
print(o.sort_values(['arm','reg','n','horizon'])[['arm','reg','n','horizon','cov','ratio','kish','relsd','warned']].round(3).to_string(index=False))

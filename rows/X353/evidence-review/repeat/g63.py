from tests.studies import canonical_hazard_time_varying as h
from cleverly.estimators.serialize import dumps,loads
import warnings
warnings.simplefilter('ignore')
c=h.law_of('crossfit')
d=c.draw(1000,217)
print(c.columns(),list(d))
d.loc[(d.Y4==0)&d.Y5.notna()&(d.A==1),'Y5']=0
for repeats in (1,2):
    orig=h.LTMLE
    h.LTMLE=lambda *a,**kw:orig(*a,**dict(kw,repeats=repeats,n_folds=5))
    r=h._estimator('crossfit','both_correct',False).fit(d,**c.columns())
    h.LTMLE=orig
    for k,e in r.estimates.items():
        if '5' in k:print(repeats,k,e.inference,e.support.reason[:120],e.support.row,e.support.label,e.node is not None,[(s.estimates[k].support.label,s.estimates[k].node is not None) for s in r.repeats], loads(dumps(r))[k].support.label)
    print(str(r.summary())[-320:])

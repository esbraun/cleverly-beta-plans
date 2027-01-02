import check
from more import *
from cleverly._cautions import Caution,merge
import importlib
tmle=importlib.import_module("cleverly.estimators.tmle")
from types import SimpleNamespace as Obj
print('furthest',merge(Caution('not_solved','not_solved',v,.01,'score') for v in (.02,.5))[0].count)
rows=[Obj(name=str(i),score=v,threshold=.01,kind='score',passed=False) for i,v in enumerate((.02,.5))]
with patch.object(tmle,'_score_equations',return_value=Obj(rows=rows)),patch.object(tmle,'score_reason',return_value='failed'),patch.object(R.counts,'half_weight_followers',wraps=R.counts.half_weight_followers) as counts:
    f=TMLE(cross_fit=False,estimands=('ey1','ey0','ate'),**opt).fit(d,**kw).single()
    print('arm counts',counts.call_count)
    for e in f.estimates.values(): print(e.name, [(m.where,m.count) for m in e.cautions if m.code=='not_solved'])

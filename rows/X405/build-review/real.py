"""Real draws through the built readers: the registered keys known to withhold, and the shown readings against base."""
import warnings,pandas as pd
from tests.studies import learned_rule_fold_covariance_properties as f, learned_rule_optimal_regret_properties as r
warnings.simplefilter("ignore")
a=pd.read_csv("rows/X405/probes/attacks.csv").fillna("")
pick=pd.concat([a[a.setting==s].head(k) for s,k in (("fold_targeting",5),("strata",6),("levels",6),("no_effect_500_rows",4),("small_constant_effect",1),("weights",1),("five_splits",1),("contrasts_reversed",1),("constant_effect",1))])
old={}
ok=0
for x in pick.itertuples():
    m=r if x.setting in r.study.CELL_REPLICATES and x.setting in("small_constant_effect","contrasts_reversed") else f
    rows=m._replication((x.setting,int(x.i),m.study.CELL_REPLICATES[x.setting],int(x.sample),int(x.fold)),m.law.draw(m.law.CELLS[x.setting],int(x.sample)))
    d=pd.DataFrame(rows); assert m._validate(d) is None
    got={("call_" if q.property==f.study.CALLS else "")+q.cell.split("__")[1] for q in d[d.withheld==1].itertuples()}
    want={h for h in x.held.split() if not h.startswith("call_") or x.setting in f.study.CALLED}
    print(x.setting,x.i,len(d),"held",sorted(got),"" if got==want else "DIFFERS "+str(want)); ok+=got==want
print(ok,"of",len(pick))

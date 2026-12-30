import sys, warnings, pandas as pd, cleverly
from joblib import Parallel, delayed
from tests.studies import boundary_node_ltmle as s
def one(i):
    warnings.simplefilter("ignore")
    frame, truth = s.draw_scenario(s.SCENARIO, s.PRIMARY_N, i)
    r = s.fit(frame, s.CELL_BY_NAME["interior_n200"]); out=[]
    for t,name in s.TARGETS.items():
        e=r.estimates[name]; lo,hi=e.plugin_interval; w=s._moved(e,e.variance).plugin_interval
        out.append((i,t,cleverly.__file__,str(e.interval_scale)[:60],float(e.psi),e.plugin_std_error,lo,hi,w[0],w[1],truth.get(name,truth.get(t))))
    return out
d=pd.DataFrame([x for r in Parallel(3)(delayed(one)(i) for i in range(1000)) for x in r],columns="i t f scale est se lo hi wlo whi truth".split())
d.to_csv("/tmp/x353/bn_base.csv",index=False)
print(d.f.unique(), d.groupby("t").scale.unique().to_dict())
o=pd.read_csv("/tmp/x353/bn.csv").query("form=='old'").merge(d,on=["i","t"],suffixes=("_o","_b"))
o["cb"]=(o.lo_b<=o.truth_b)&(o.truth_b<=o.hi_b); o["co"]=(o.lo_o<=o.truth_b)&(o.truth_b<=o.hi_o)
print(o.groupby("t")[["cb","co"]].mean()); print((o.se_o-o.se_b).abs().max(), (o.lo_o-o.lo_b).abs().groupby(o.t).max(),(o.lo_b-o.wlo).abs().groupby(o.t).max())

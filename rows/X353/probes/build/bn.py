"""Both forms of the supplement on the committed primary draws of boundary-node-ltmle."""
import sys, warnings, numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import boundary_node_ltmle as s
def one(i):
    warnings.simplefilter("ignore")
    frame, truth = s.draw_scenario(s.SCENARIO, s.PRIMARY_N, i)
    r = s.fit(frame, s.CELL_BY_NAME["interior_n200"])
    out=[]
    for t,name in s.TARGETS.items():
        e=r.estimates[name]; v=e.variance
        for form,var in (("new",v),("old",v if e.node is None else v-e.node.node_variance+e.node.decision_variance)):
            q = s._moved(e,var); lo,hi=q.plugin_interval
            if form=="new":
                a,b=e.plugin_interval; assert abs(a-lo)+abs(b-hi)<1e-12
            tr=truth.get(name, truth.get(t))
            out.append((i,t,form,float(e.psi),q.plugin_std_error,lo,hi,tr))
    return out
if __name__=="__main__":
    n=int(sys.argv[1]); d=pd.DataFrame([x for r in Parallel(int(sys.argv[2]))(delayed(one)(i) for i in range(n)) for x in r],columns="i t form est se lo hi truth".split())
    d.to_csv("/tmp/x353/bn.csv",index=False)
    g=d.assign(cov=(d.lo<=d.truth)&(d.truth<=d.hi)).groupby(["t","form"])
    print(pd.DataFrame({"cov":g["cov"].mean(),"ratio":g.se.mean()/g.est.std(),"bias":g.est.mean()-g.truth.mean()}))

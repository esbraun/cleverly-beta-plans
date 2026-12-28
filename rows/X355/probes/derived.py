"""Shifts carried by gradient: difference, ratio (log), and the late-start law. B of each quantity and its coverage."""
import sys
import proto2 as proto
from late2 import *
from cleverly.longitudinal import LTMLE
def one(a):
    n,l,s,m=a; proto.LOG.clear(); proto.MODE=m
    A=DynamicRegimen("late",mk(.5,l,.8).plan); N=DynamicRegimen("nolate",mk(.5,0.,.8).plan)
    o=dict(reference="never",horizons=[3],outcome_learner=lr(),treatment_learner=lr(),censoring_learner=lr(),random_state=0,n_folds=1,simultaneous=False)
    o.update(dict(survival_model="hazard",targeting="iterative") if m=="hazard" else dict(pseudo_learner=LinearRegression()))
    r=LTMLE({"late":A,"nolate":N,"never":0},**o).fit(draw_c(n,s),outcome=[f"Y{k}" for k in (1,2,3)],treatment=[f"A{k}" for k in (1,2,3)],censoring=[f"C{k}" for k in (1,2,3)],baseline=["W"])
    f=lambda x:f"risk_regimen[{x} @ t=3]"; e=r.estimates[f("late")]; c=r.contrast(lambda v:v[0]-v[1],[f("late"),f("nolate")]); rr=r.ratio(f("late"),f("nolate"))
    U={k:u for k,u,_ in proto.LOG}; d=U["late"]*(e.psi*(1-e.psi))**.5; t=truth(.5,l,.8); t0=truth(.5,0.,.8)
    lse=(np.log(rr.ci[1])-np.log(rr.ci[0]))/3.92
    return n,l,m,d/e.plugin_std_error,d/c.plugin_std_error,d/e.psi/lse,c.ci[0]<=t-t0<=c.ci[1],rr.ci[0]<=t/t0<=rr.ci[1]
if __name__=="__main__":
    J=[(1000,l,s,m) for l in (.01,.0005) for m in ("hazard","iter") for s in range(20)]
    with ProcessPoolExecutor(2) as e: R=pd.DataFrame(list(e.map(one,J)),columns="n l m B_mean B_diff B_ratio cov_diff cov_ratio".split())
    print(R.groupby(["n","l","m"]).mean().round(3).to_string())

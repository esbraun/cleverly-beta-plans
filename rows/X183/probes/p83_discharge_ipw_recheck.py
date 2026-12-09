import numpy as np
from cleverly.datasets import make_discharge_practices
def expit(x): return 1/(1+np.exp(-x))
for sd in (822,823):
    f,t=make_discharge_practices(n=2_000_000,seed=sd)
    r,ag,u=(f[c].to_numpy() for c in ("discharge_risk","age","prior_utilization"))
    nav=f["transition_navigation"].to_numpy(); fu=f["followup_booked"].to_numpy(); y=f["stayed_home"].to_numpy()
    g=expit(-0.3+0.7*r-0.3*ag+0.2*u); pf=expit(-0.8+1.5*nav+0.3*r-0.2*ag)
    a1=nav*y/g-(1-nav)*y/(1-g); a2=fu*y/pf-(1-fu)*y/(1-pf); n=len(y)
    print(sd,(a1.mean()-t["total[transition_navigation]"])/(a1.std()/np.sqrt(n)),(a2.mean()-t["total[followup_booked]"])/(a2.std()/np.sqrt(n)), (nav.mean()-t["share[transition_navigation]"])/np.sqrt(.25/n))

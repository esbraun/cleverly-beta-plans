"""Own count of draws with a constant level among scored followers, visit by visit, for "treat, then continue if L2 > 0"."""
import sys,importlib,numpy as np
from tests.studies.evidence.registry import *
def flag(y,k,levels):
    k=k&np.isfinite(y); v=y[k]
    if not len(v): return "empty"
    if np.ptp(v)==0: return "all"
    return "level" if any(np.ptp(v[a[k]==b])==0 for a in levels for b in np.unique(a[k])) else ""
from collections import Counter
for name,scn in (("canonical_ltmle_survival","censored_survival_curve"),("canonical_ltmle_survival_crossfit","censored_survival_curve"),("canonical_ltmle_competing_crossfit","censored_competing_risk_curve")):
    m=importlib.import_module("tests.studies."+name); st=next(v for v in vars(m).values() if type(v).__name__=="StudyRecord" and v.replicates)
    c=Counter()
    for j in range(st.replicates):
        f=m.draw_scenario(scn,st.n_of(scn),j)[0]; g=lambda x:f[x].to_numpy()
        a,b,l=g("A1"),g("A2"),g("L2"); k=(a==1)&(b==(l>0))
        for x in("C1","C2"):
            if x in f: k&=g(x)==1
        if "Y1" in f: k&=g("Y1")==0
        if "D1" in f: k&=(g("D1")==0)&(g("R1")==0)
        for y in (["R2","D2"] if "R2" in f else ["Y2"]):
            h=flag(g(y).astype(float),k,[b]); 
            if h: c[y,h]+=1
            z=g(y).astype(float)
            if np.ptp(z[k&(b==0)&np.isfinite(z)])==0: c[y,"b=0 only"]+=1
            if np.ptp(z[k&(b==1)&np.isfinite(z)])==0: c[y,"b=1 only"]+=1
    print(name,st.replicates,list(f.columns),dict(c))

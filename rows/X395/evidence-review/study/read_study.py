"""Independent reading of the study's rows: every gate from the plan's text, and exact intervals."""
import pandas as pd, numpy as np
from scipy.stats import beta
d=pd.read_csv("rows.csv.gz"); T={"primary":.95/.99,"median":.95/.99,"fixed":.936/.99,"ordinary":.5}
assert len(d)==32000 and d.groupby(["law","role"]).i.nunique().eq(4000).all() and not d.duplicated(["law","role","i"]).any() and (d.smoke==0).all()
for (law,role),x in d.groupby(["law","role"],sort=False):
    t=T[law]; s=x[x.shown==1]; cov=((s.low<=t)&(t<=s.high)); old=((s.old_low<=t)&(t<=s.old_high)); ab=(s.low>t).sum(); be=(s.high<t).sum()
    ex=np.log(s.high/s.low)/np.log(s.old_high/s.old_low)-1; k=cov.sum(); sup=s.label=="supported"
    assert k==x.covered.sum() and old.sum()==x.base.sum() and ab==x.above.sum() and be==x.below.sum() and np.allclose(ex+1,s.log_factor)
    side=((s.low!=s.old_low)&(s.high!=s.old_high)).sum(); lo,hi=beta.ppf(.005,k,4001-k),beta.ppf(.995,k+1,4000-k)
    print(law,role,"shown",len(s),"cov",k,round(k/4000,4),f"99% [{lo:.4f},{hi:.4f}]","today",round(old.sum()/4000,4),"above",ab,"below",be,"len",round(ex.mean(),4),"resc",(cov&~old).sum(),"rev",(old&~cov).sum(),"exposure",4000-len(s)+x.switched.sum(),"both moved",side,"narrower",((s.low>s.old_low)|(s.high<s.old_high)).sum(),"supp n/new/old",sup.sum(),round(cov[sup].mean(),4),round(old[sup].mean(),4),"rej new/old",round(((s.low>1)|(s.high<1)).mean(),4),round(((s.old_low>1)|(s.old_high<1)).mean(),4),dict(x.status.value_counts()))

import sys,glob; sys.path.insert(0,'/tmp/x353'); import warnings; warnings.simplefilter('ignore')
import pandas as pd,numpy as np
from sup import cand,Z
for f in ["stay_300_5_2000_.002_.15_.25_.001","stay_300_6_2000_.002_.15_.5_.001","stay_250_7_2000_.003_.2_.05_.001"]:
    D=pd.read_pickle(f"/tmp/x353/out_{f}.pkl"); D=D[D.label=="supported"].reset_index(drop=True); D=D[D.psi.between(1e-9,1-1e-9)]
    L=lambda p:np.log(p/(1-p)); s=D.psi*(1-D.psi); lo=D.lo
    sh=np.abs(L(D.psi)-L(D.truth))<=Z*D.se/s
    c=cand(D); act=(D.lo<=D.truth)&(D.truth<=D.hi)
    print(f,"shipped ci",round(act.mean(),3),"logit recomputed",round(sh.mean(),3),{k:round((np.abs(L(D.psi)-L(D.truth))<=Z*v/s).mean(),3) for k,v in c.items()})
    fl=D.nodes.str.len()>0; print("  flagged",fl.sum(),{k:round((np.abs(L(D.psi)-L(D.truth))<=Z*v/s)[fl].mean(),3) for k,v in c.items()})

import sys; sys.path.insert(0,'/tmp/x353'); import warnings; warnings.simplefilter('ignore')
import pandas as pd,numpy as np; from sup import cand,Z; from scipy.stats import beta,binom
L=lambda p:np.log(p/(1-p))
for f in ["5_2000_.002_.15_.25","6_2000_.002_.15_.5","7_2000_.003_.2_.05","8_2000_.004_.05_.3"]:
    D=pd.read_pickle(__import__('glob').glob(f"/tmp/x353/out_stay_*_{f}_.001.pkl")[0]); D=D[(D.t==3)].reset_index(drop=True); N=len(D); D=D[D.psi.between(1e-9,1-1e-9)]
    s=D.psi*(1-D.psi); c=cand(D); fl=D.nodes.str.len()>0; err=D.psi-D.truth
    row=[f,"fits",N,"flagged",round(fl.mean(),2),"supported",round((D.label=="supported").mean(),2),"bias/sd",round(err.mean()/err.std(),2)]
    for k in ("A today","D reach+plug mass"):
        h=np.abs(L(D.psi)-L(D.truth))<=Z*c[k]/s; p=h[fl].mean(); n=int(2400*fl.mean()); lo=[beta.ppf(.005,x,n-x+1) if x else 0 for x in range(n+1)]; ok=np.array(lo)>=.90
        row+=[k,"flagged",round(p,3),"all",round(h.mean(),3),"SE/SD",round(np.sqrt((c[k]**2).mean())/err.std(),2),"P(gate .90, 2400 draws)",round(binom.pmf(np.arange(n+1),n,p)[ok].sum(),3)]
    print(*row)

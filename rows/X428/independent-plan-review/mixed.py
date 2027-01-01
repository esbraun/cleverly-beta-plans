# Usage: mixed.py FIRST STOP. The mixed law by what the small group answered, with the cautions of X413 (run on d78172a3).
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"probes")); a,b=map(int,sys.argv[1:3]); sys.argv=["x"]
import clus, base, warnings, numpy as np, pandas as pd; warnings.simplefilter("ignore")
R=[]
for i in range(a,b):
    d,t=base.data("few",i,"mixed",[428,31337,i])
    f=base.fit(d,["par","paf","ey0","ey_obs"],"mixed",id="Z"); y=d.Y[(d.W==1)&(d.A==1)&(d.R==1)]
    st="none" if not len(y) else "equal" if y.nunique()==1 else "both"
    for k in ("par","paf"):
        e=f[k]; lo,hi=e.ci; se=e.plugin_std_error; r=(hi-lo)/2/se*np.sqrt(se**2+clus.added(f,k,d.Z.to_numpy(),lin=k=="paf"))
        R.append((k,st,lo<=t[k]<=hi,e.psi-r<=t[k]<=e.psi+r," ".join(sorted({c.code for c in getattr(e,"cautions",())})) or "-"))
d=pd.DataFrame(R,columns="k st main rule codes".split()); d.to_csv(f"mix{a}.csv",index=False)

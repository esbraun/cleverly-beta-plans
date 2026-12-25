"""Finding 4: how far the derived interval moves when the curve holds fewer degrees of freedom."""
from common import *
from f4_singletons import panel, one, diff
import sys
out=[]
def q(e): return float(e.ci[1]-e.ci[0]) if e.supplies_inference else float("nan")
for kind in ("binary","skewed"):
  for ev in (2,3,None):
    R=[]
    for seed in range(12):
      d = panel(12, seed=seed, binary=True); r=np.random.default_rng(100+seed)
      cell=(d.A1==1)&(d.A2==1)
      if kind=="binary":
        if ev: d.loc[cell,"Y"]=(np.arange(12)<ev).astype(float)
        fam="binomial"
      else:
        if ev!=2: continue
        d["Y"]=d.L2+d.A2+r.exponential(size=len(d))-1; fam="gaussian"
      a,b=fit(d,family=fam),fit(d,family=fam,id="id")
      if not (a[MODIFIER].supplies_inference and b[MODIFIER].supplies_inference): continue
      ca,cb=a.contrast(one,[MODIFIER]),b.contrast(one,[MODIFIER])
      R.append((q(a[MODIFIER]),q(b[MODIFIER]),q(cb), a[MODIFIER].effective_df, cb.effective_df, a[MODIFIER].pvalue, cb.pvalue))
    if R:
      R=np.array(R,float); x=R[:,2]/R[:,1]
      print(kind,"events",ev,"n",len(R),"derived/named width with ids: min %.3f median %.3f max %.3f"%(x.min(),np.median(x),x.max()),"| ids/no ids named %.4f"%np.median(R[:,1]/R[:,0]), "| df", R[int(np.argmin(x)),3:5].round(2), "p",R[int(np.argmin(x)),5:].round(4))

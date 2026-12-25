"""Coverage of the modifier and the first blip with 3 to 9 thin rows, by outcome and level."""
import sys, dataclasses
from cleverly.exceptions import CleverlyError
from common import *
reps=int(sys.argv[1])
def panel(kind,k,rare,seed,n=1000):
    r=np.random.default_rng([k,rare,seed]); w=r.integers(0,2,n); a1=r.integers(0,2,n); a2=r.integers(0,2,n)
    e=np.flatnonzero(a1==1); a2[e]=1-rare; a2[r.choice(e,k,replace=False)]=rare; l2=w+a1+r.normal(size=n)
    if kind=="binary": y=(r.random(n)<.35+.1*a1+a2*(.1+.1*a1)).astype(float); t=(.1,.1)
    else: y=w+l2+a1+(.5+.7*a1)*a2+r.normal(size=n); t=(2.,.7)
    d=pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=y))
    if kind=="weighted": d["wt"]=r.lognormal(0,.5,n)
    return d,t
for kind in ("normal","binary","weighted"):
  for rare in (0,1):
    for k in (3,4,5,6,9):
      C=[];ref=0;why=""
      for s in range(reps):
        d,t=panel(kind,k,rare,s)
        try: r=fit(d,family="binomial" if kind=="binary" else "gaussian",**({"weights":"wt"} if kind=="weighted" else {}))
        except Exception as ex: ref+=1; why=str(ex)[:60]; continue
        row=[]
        for nm,tr in ((MODIFIER,t[1]),(FIRST,t[0]) if rare==0 else (MODIFIER,t[1])):
            e=r[nm]; row.append((e.ci[0]<=tr<=e.ci[1]) if e.supplies_inference else np.nan)
        C.append(row)
      if len(C)<20: print(kind,"rare",rare,"rows",k,"returned",len(C),"refused",ref,why); continue
      C=np.array(C,float); print(kind,"rare",rare,"rows",k,"returned",len(C),"cover modifier %.3f first/mod %.3f withheld %.3f"%(np.nanmean(C[:,0]),np.nanmean(C[:,1]),np.isnan(C[:,0]).mean()))

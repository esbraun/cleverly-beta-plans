"""X333 diagnostic. Run from cleverly-tmle at 0c2e4d0b: python <this file>"""
from singular_fold import *
from singular_fold import _orig, _patched
from sklearn.dummy import DummyClassifier
seen={}
for seed in range(400):
    f0=frame(seed,300,None,10)
    from cleverly.learners.crossfit import random_partition
    folds=[t for _,t in random_partition(300,5,seed=seed)]
    cells=[[int(((f0.V.values[t]==1)&(f0.A.values[t]==a)).sum()) for a in (0,1)] for t in folds]
    kind="empty fold" if any(sum(c)==0 for c in cells) else ("one-arm fold" if any(min(c)==0 for c in cells) else "all cells")
    if seen.get(kind,0)>=2: continue
    seen[kind]=seen.get(kind,0)+1
    TMLE._fold_estimates=_patched if kind=="empty fold" else _orig
    only1=any((c[0]==0)!=(c[1]==0) for c in cells)
    for ax in ("identity","difference"):
      out=[]
      for lo,hi in ((0,1),(1,0),(37.2,41.9)):
        f=f0.copy(); f["V"]=lo+(hi-lo)*f["V"]
        for sch in ("fold","pooled"):
            e=list(fit(f,sch,seed,g=DummyClassifier(),**axis(ax)).estimates.values())[-1]
            out.append(f"{sch} {e.psi*(hi-lo):.6f}")
      print(kind,"(also a one-arm fold)" if only1 else "",seed,ax,out,flush=True)

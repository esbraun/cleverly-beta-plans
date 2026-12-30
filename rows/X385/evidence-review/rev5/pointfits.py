"""few-cluster-point-estimands: coverage of regime contrasts and means today, and with X385's one-visit rule.
Study's own laws, property seeds, fits and reader. Fits only draws where a rule's followers in an arm are constant
(new flag: the arm itself varies). Unflagged draws keep their row, so the loss = covered flagged draws / N."""
import numpy as np, sys
from collections import defaultdict
from tests.studies import few_cluster_point_estimands as S
name,fit,J,N=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
spec=S.law(name); R=[r for r in S.regimes(spec) if type(r).__name__=="Rule"]
T=defaultdict(lambda:[0,0,0]); cols=None
for i in range(N):
    f=S.draw(name,J,"regime",S.draw_seed(name,"regime",J,i,"property")); y=f["Y"].to_numpy(); a=f["A"].to_numpy(); hit=[]
    for r in R:
        d=np.asarray(r.rule(f))
        if any(((a==d)&(a==b)).any() and np.ptp(y[(a==d)&(a==b)])==0 and np.ptp(y[a==b])>0 for b in (0,1)): hit.append(r.name if hasattr(r,"name") else r.label)
    if not hit: continue
    try: rows=S.fit_rows(fit,"regime",name,J,i,f,requested=N)
    except Exception as e: T["ERROR "+type(e).__name__][0]+=1; continue
    for w in rows:
        if w["role"]!="positive": continue
        for h in hit:
            for s in (f"ey_regime[{h}]",f"ate_regime[{h} vs treat]"):
                if s in w["cell"]:
                    k=T[s]; shown=not w["withheld"]; k[0]+=1; k[1]+=shown; k[2]+=w["covered"]
for k,v in T.items(): print(name,fit,J,N,k,"flagged %d shown %d covered %d loss %.3f"%(*v,v[2]/N),flush=True)

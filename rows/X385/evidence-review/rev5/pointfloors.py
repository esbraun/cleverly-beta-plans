"""Rule means of few-cluster-point-estimands whose followers in one arm share one outcome, while the arm varies.
The study's own laws, seeds and rules, from the data alone. Also today's interval on those draws (in sample, known)."""
import numpy as np, sys
from tests.studies import few_cluster_point_estimands as S, few_cluster_point_laws as L
N=int(sys.argv[2])
print("rows: law, clusters | share of property draws with a newly constant arm, by rule (w1>.84, >0, >-.84, w1<0, index<0)")
for name in sys.argv[1].split(","):
    for J in (8,9,10,15,20,30,39):
        spec=S.law(name); R=[r for r in S.regimes(spec) if type(r).__name__=="Rule"]; c=np.zeros(len(R),int); ns=0
        for i in range(N):
            f=S.draw(name,J,"regime",S.draw_seed(name,"regime",J,i,"property")); y=f["Y"].to_numpy(); a=f["A"].to_numpy(); ns+=len(f)
            for k,r in enumerate(R):
                d=np.asarray(r.rule(f)) if hasattr(r,"rule") else np.asarray(r.function(f))
                for b in (0,1):
                    q=(a==d)&(a==b)
                    if q.any() and np.ptp(y[q])==0 and np.ptp(y[a==b])>0: c[k]+=1; break
        print(name,J,round(ns/N),"|",*(f"{x/N:.3f}" for x in c),flush=True)

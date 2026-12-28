"""M1 by coverage: a forest or 10 neighbours as treatment learner, few units untreated at visit 1.
Nobody untreated starts late. The policy treats half at visit 1 and starts `late` of the untreated at visit 2.
The risk there is .3+gap, elsewhere .3, so the truth is .3+gap*.5*late.
argv: share untreated, late, gap, seeds."""
import sys
from common import *
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
p0,late,gap,R=float(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4])
L={"forest":lambda:RandomForestClassifier(60,min_samples_leaf=5,random_state=0,n_jobs=1),"knn":lambda:KNeighborsClassifier(10)}
out={k:[] for k in L}
for seed in range(R):
    g=np.random.default_rng(seed); n=2000; w=g.normal(size=n)
    a1=(g.random(n)>=p0).astype(int); a2=a1*g.integers(0,2,n)
    f=pd.DataFrame(dict(W=w,A1=a1,A2=a2,Y=(g.random(n)<.3).astype(int)))
    for k,l in L.items():
        r=two_visits(f,late,n_folds=3,treatment_learner=l()); e=r["ey_regimen[q]"]; lo,hi=e.plugin_interval
        x=next(iter(r.fits.values())); z=((x.cumulative_unbounded[:,0]==0)&(a1==0)).sum()/(a1==0).sum()
        out[k].append((z,record(r,"q").share,e.inference==UNSEEN,e.supplies_inference,lo<=.3+gap*.5*late<=hi))
for k,v in out.items():
    v=np.array(v,float); s=v[:,3]==1
    print(f"p0 {p0} late {late} gap {gap} {k}: zero prob {v[:,0].mean():.2f} U {v[:,1].mean():.3f} (truth {.5*late}) unseen {v[:,2].mean():.2f} shown {s.sum()}/{R} coverage all {v[:,4].mean():.2f} shown {v[s,4].mean() if s.any() else float('nan'):.2f}",flush=True)

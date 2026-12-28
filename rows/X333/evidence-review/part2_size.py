"""How far a shift by 1 of a modifier that is nearly constant in one fold moves its slope, in SEs."""
import sys
from part2_probes import *
warnings.simplefilter("ignore")
link,rare,delta=sys.argv[1],sys.argv[2]=="rare",float(sys.argv[3])
rows=[]
for seed in range(10):
    zz=np.random.default_rng(100+seed).normal(size=N)
    for b in (2.,8.):
        out=[]
        for s in (0,1):
            d=frame(np.concatenate([t[:30] for t in (FOLDS[1:] if rare else FOLDS)]),seed=seed).assign(U=zz+s)
            d.loc[i,"U"]=s+delta*zz[i]; d["Y"]+=4+0*zz; d.loc[i,"Y"]=(d.Y[i]+b/2*zz[i]*d.A[i]).clip(0.01,19.9)
            r=fit(d,targeting_scheme="fold",outcome_learner=DummyRegressor(),**both(link)).single(); e=list(r.estimates.values())[-1]
            out.append((e.psi,e.plugin_std_error,fl(r).converged))
        rows.append((abs(out[1][0]-out[0][0])/out[0][1],out[1][2]))
m=np.array([r[0] for r in rows]); c=[r[1] for r in rows]
print(link,sys.argv[2],delta,f"move in SE: median {np.median(m):.2e} max {m.max():.2e}; converged {sum(c)}/20")

"""Is what is left at spread 1e-9 only the rounding of 1 + 1e-9 z?"""
from part2_probes import *
zr=((1+1e-9*z)-1)/1e-9
import probes
for kw in ({},{"fluctuation":"linear"}):
    for lab,zz,s in (("exact z, shift 0",z,0),("rounded z, shift 0",zr,0),("shift 1",z,1)):
        d=frame(np.concatenate([t[:30] for t in FOLDS[1:]])).assign(U=z+s); d.loc[i,"U"]=s+1e-9*zz[i]; d.loc[i,"Y"]+=2*z[i]*d.A[i]
        r=fit(d,targeting_scheme="fold",outcome_learner=DummyRegressor(),**both("difference"),**kw).single()
        print(kw,lab,f"{list(r.estimates.values())[-1].psi:.12f}",fl(r).converged,f"{fl(r).folds[0].trace[-1]:.1e}")

"""Byte fingerprints of fits whose folds are all well conditioned, and of ordinary missing-feature folds."""
import hashlib, sys
from test_projection_fold_rank import *
from part2_probes import both
K=int(sys.argv[1])
def fp(r):
    a=[]
    for e in r.estimates.values(): a.extend([e.psi,e.variance,e.plugin_std_error,*e.influence_curve])
    for f in r.fluctuations.values():
        a.extend([*f.epsilon,*f.score,*f.targeted.observed])
        for v in f.targeted.arms.values(): a.extend(v)
    if r.cv_targeting:
        for v in r.cv_targeting.fold_estimates.values(): a.extend(v)
    if r.bootstrap:
        for v in r.bootstrap.draws.values(): a.extend(v)
    return hashlib.sha256(np.asarray(a,float).tobytes()).hexdigest()[:12], [round(float(e.psi),12) for e in r.estimates.values()][-1]
full=frame(np.arange(0,N,2)).assign(wt=np.linspace(.2,2,N),id=np.arange(N)//3)
miss=frame(np.concatenate([t[:8] for t in FOLDS[1:]])).assign(wt=np.linspace(.2,2,N),id=np.arange(N)//3)
opts=[{},dict(fluctuation="linear"),dict(stopping="scaled_var"),dict(stopping="sample_size"),dict(columns={"weights":"wt"}),dict(columns={"id":"id"}),dict(repeats=2),dict(targeting="one_step"),dict(targeting_scheme="pooled"),dict(n_bootstrap=4),dict(target_weights=True)]
axes=dict(plain={},diff=contrast(),lr=contrast("log_ratio"),msm=msm(additive=True),log=msm("log",additive=True))
c=0
for dn,d in (("full",full),("miss",miss)):
    for an,ax in axes.items():
        for j,o in enumerate(opts):
            for cod in ((0,1),(37.2,41.9)):
                c+=1
                if c%4!=K: continue
                try: r=fit(coded(d,cod),**({"targeting_scheme":"fold"}|ax|o)).single(); out=fp(r)
                except Exception as e: out=(type(e).__name__,str(e)[:50])
                print(dn,an,j,cod[0],*out)

"""Own-curve kurtosis of the price study's estimands from one large fit (Monte Carlo, n rows)."""
import sys, time, warnings, numpy as np
warnings.simplefilter("ignore")
from tests.studies import canonical_mtp_pricing as P
from tests.studies import mtp_pricing_common as C
tau=int(sys.argv[1]); est=sys.argv[2]; learners=sys.argv[3]; n=int(sys.argv[4]); seed=int(sys.argv[5])
frame=C.sample(n, seed, tau); t0=time.time()
kw={} if learners=="primary" else dict(outcome_learner=C.FinalOutcome(),pseudo_learner=C.SplinePseudo())
alpha=P.PRIMARY_ALPHA if (est=="ltmle" and learners=="primary") else None
res=P.fit(frame,tau,estimator=est,alpha=alpha,**kw)
for name in P.names():
    D=np.asarray(res[name].influence_curve,float); d=D-D.mean(); v=np.mean(d**2)
    k=np.mean(d**4)/v**2; g=np.mean(d**3)/v**1.5
    # block (10 chunks) spread of kappa as a crude MC check
    ks=[np.mean(c**4)/np.mean(c**2)**2 for c in np.array_split(d,10)]
    print(f"tau{tau} {est} {learners} seed{seed} {name}: sd={np.sqrt(v):.4f} skew={g:.2f} kappa={k:.1f} n_kappa={int(np.ceil((k-1)/0.0625))} chunk-kappa range {min(ks):.0f}-{max(ks):.0f} max|d|/sd={np.abs(d).max()/np.sqrt(v):.0f}",flush=True)
print("secs",round(time.time()-t0,1))

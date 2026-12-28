"""Is `singular and basis is None` ever true in the ruled solver, and is the flag needed there?"""
from part2_probes import *
import cleverly.fluctuation.iterative as I
seen=[]; old=I._newton_logistic
def rec(*a,**k): seen.append(k.get("singular")); return old(*a,**k)
I._newton_logistic=rec
warnings.simplefilter("ignore")
d=frame(np.concatenate([t[:8] for t in FOLDS[1:]])).assign(U=np.random.default_rng(104).normal(size=N)); d["Y"]+=d["U"]*d["A"]
for link in ("difference","log_ratio"):
    for stop in ("relative","scaled_var","sample_size"):
        o=[]; 
        for c in ((0,1),(1,0),(60,61),(37.2,41.9)):
            seen.clear(); r=fit(coded(d,c),stopping=stop,targeting_scheme="fold",**both(link)).single(); e=list(r.estimates.values())[-1]
            o.append((f"{e.psi:.12f}",fl(r).converged,sum(bool(s) for s in seen),len(seen)))
        print(link,stop,o)

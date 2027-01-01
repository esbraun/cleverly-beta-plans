"""Run from beside the checkouts. Independent screen, one process."""
import sys, warnings, time
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "X424/independent-plan-review"))
import pole
import cover as c


def sample(name, i):
    law = pole.LAWS[name]
    p, g, q, pi = (np.asarray(law[k]) for k in ("pw", "g", "q", "pi"))
    b, a = q @ p
    o = (q[0]*(1-g)+q[1]*g) @ p
    seed=[426870119,71,list(pole.LAWS).index(name),i,81]
    if "review" in sys.argv: seed=[424,5503,list(pole.LAWS).index(name),i]
    rng = np.random.default_rng(seed)
    w = rng.choice(2, law["n"], p=p)
    t = rng.binomial(1, g[w])
    r = rng.binomial(1, pi[t,w])
    y = np.where(r, rng.binomial(1, q[t,w]), np.nan)
    return pd.DataFrame(dict(A=t, R=r, Y=y, W=w)), (a/b, b/o, a*(1-b)/(b*(1-a)), 1-b/o)


def fit(d, more=(), **kw):
    return c.TMLE(outcome_learner=c.ix(), treatment_learner=c.lr(),
                  missingness_learner=c.ix(), cross_fit=False, simultaneous=False,
                  random_state=1, estimands=("ey0","ey1","ey_obs","rr","or","paf")+more
                  ).fit(d, delta="R", outcome="Y", treatment="A", covariates=["W"], **kw).single()


def ratios(f):
    return f["rr"], f.ratio("ey0","ey_obs",kind="rr"), f["or"], f["paf"]


if __name__ == "__main__":
    start = time.process_time()
    for law in ("few","extrap","ref_p2","ordinary"):
        rows = []
        for i in range(int(sys.argv[1])):
            d, truth = sample(law,i)
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                es = ratios(fit(d))
            if not i:
                print(law,truth,[(e.psi,e.plugin_interval,e.support.label) for e in es],
                      sorted(set(type(w.message).__name__ for w in seen)))
            rows.append([lo <= t <= hi for e,t in zip(es,truth) for lo,hi in [e.plugin_interval]])
        print(law,np.sum(rows,axis=0),time.process_time()-start,flush=True)

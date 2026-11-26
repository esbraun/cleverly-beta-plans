import sys, time, warnings, os
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, pandas as pd
from concurrent.futures import ProcessPoolExecutor
from sklearn.linear_model import LogisticRegression
from design_calc import laws
from vi_law2 import bh

CANDS = [f"X{j+1}" for j in range(10)] + ["Z"]
def key_of(e):
    return e.candidate if e.candidate != "Z" else ("Z:1" if "1" in e.parameter.split("[")[1].split(" vs")[0] else "Z:2")

def one(args):
    name, n, rep = args
    from cleverly import variable_importance
    from cleverly.estimators import TMLE
    law = laws()[name]
    f = law.sample(n, np.random.default_rng([20261126, sum(map(ord, name)), rep]))
    est = TMLE(outcome_learner=LogisticRegression(C=1e6, max_iter=2000),
               treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
               cross_fit=False, simultaneous=False, random_state=0)
    t = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = variable_importance(f, outcome="Y", candidates=CANDS, covariates=["W"], estimator=est, keep_fits=False)
    el = time.perf_counter() - t
    out = []
    for e in res.entries:
        out.append(dict(law=name, rep=rep, key=key_of(e), psi=e.estimate.psi, se=e.estimate.std_error, lo=e.estimate.ci[0], hi=e.estimate.ci[1],
                        p=e.estimate.pvalue, padj=e.adjusted_pvalue, support=e.estimate.support.label, secs=el))
    return out

if __name__ == "__main__":
    n = int(sys.argv[1]); R = int(sys.argv[2]); names = sys.argv[3].split(",") if len(sys.argv) > 3 else list(laws())
    jobs = [(nm, n, r) for nm in names for r in range(R)]
    t = time.perf_counter()
    with ProcessPoolExecutor(4) as ex:
        rows = [row for res in ex.map(one, jobs, chunksize=4) for row in res]
    wall = time.perf_counter() - t
    df = pd.DataFrame(rows); df.to_parquet(f"pilot_n{n}_R{R}.parquet")
    print(f"wall {wall:.1f}s for {len(jobs)} runs on 4 procs; mean per-run fit time {df.groupby(['law','rep']).secs.first().mean():.3f}s")

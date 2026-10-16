"""Engine cost of one bootstrap resample per primary scenario (single fold LTMLE, plans the
engine supports), on one drawn sample collapsed to distinct rows.  Usage: python timing.py S2"""
import sys
import time

import numpy as np

sys.path[:0] = ["/home/claude/x39-head-wt/src", "/home/claude/x39-head-wt",
                "/home/claude/cleverly-beta-plans/_x39/sefix"]
import eng  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import long_horizon_design as D  # noqa: E402

study = sys.argv[1]


def collapse(df):
    key = df.fillna(-9.0).to_numpy()
    uniq, first, inverse, counts = np.unique(key, axis=0, return_index=True, return_inverse=True,
                                             return_counts=True)
    return df.iloc[first].reset_index(drop=True).copy(), inverse.reshape(-1), counts.astype(float)


for x in D.STUDIES[study].SCENARIOS:
    if x.n_folds != 1 or x.msm:
        continue
    df = law_.draw(x.K, x.m, x.n, D.stream_seed(f"sefix-timing|{x.name}", 0), x.law)
    sub, inv, counts = collapse(df)
    fr = eng.sample_frame(sub, x.K, x.m)
    p0 = counts / x.n
    fr.p = p0
    t0 = time.process_time()
    Ps = {}
    skipped = []
    for pl in x.plans:
        try:
            P = eng.Plan(fr, pl)
            P.run(p0, warm=False, keep=True)
            Ps[pl] = P
        except Exception as exc:  # plan the engine does not build
            skipped.append(f"{pl}({type(exc).__name__})")
    fit = time.process_time() - t0
    rng = np.random.default_rng(0)
    reps = 10
    t0 = time.process_time()
    for _ in range(reps):
        c = rng.multinomial(x.n, p0) / x.n
        for P in Ps.values():
            P.run(c)
    per = (time.process_time() - t0) / reps
    print(f"{study} {x.name:28s} n {x.n:6d} K {x.K} m {x.m} distinct {len(sub):6d} plans {len(Ps)} "
          f"fit {fit:.2f}s resample {per:.3f}s skipped {skipped}", flush=True)

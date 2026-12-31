"""Development only. Paired controls on the three fault laws."""

import sys
import time
from pathlib import Path
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "probes"))
from dataclasses import replace

import numpy as np
import pandas as pd
from cleverly.interventions import Stochastic
from reproduce import TMLE, AdaptiveIPTW, Rule, Static, c, laws
from trial import addition, draws


def fresh(i, j, thin):
    rng = np.random.default_rng([39638971, i, j, thin])
    seed = int(rng.integers(1, 2**30))
    if j < 2:
        n = 4000
        S = rng.binomial(1, 0.05, n)
        A = rng.binomial(1, 0.1, n)
        Y = rng.binomial(1, np.where(S, 0.1, 0.2))
        frame = pd.DataFrame(dict(S=S, A=A, Y=Y, X=rng.normal(size=n)))

        def d(w):
            return np.asarray(w["S"]).astype(int)

        def s(w):
            return np.column_stack([1 - 0.9 * d(w), 0.9 * d(w)])

        return (
            AdaptiveIPTW(
                form=("targeted", "one_step")[j],
                n_folds=5,
                repeats=5,
                cross_fit=True,
                simultaneous=False,
                random_state=seed,
                reduced_outcome_learner=laws.DesignBasisGLM(1),
                interventions=[
                    Static(0, name="never"),
                    Rule(d, name="d", rule_kind="known"),
                    Stochastic(s, name="s", density_kind="known"),
                ],
            )
            .fit(
                frame,
                outcome="Y",
                treatment="A",
                covariates=["S", "X"],
                treatment_probabilities=np.tile([0.9, 0.1], (n, 1)),
            )
            .single()
        )
    if j == 2:
        frame, t, rev, cov, q, g, kw, known = c._point(
            "hidden_side" if thin else "two_ways", rng, 6000
        )
        if thin == 1:
            frame["Y"] = rng.binomial(
                1, np.where(frame.S, np.where(frame.A, 0.16, 0.05), 0.2)
            )
        return (
            TMLE(
                outcome_learner=q,
                treatment_learner=g,
                cross_fit=True,
                n_folds=2,
                repeats=3,
                simultaneous=False,
                random_state=seed,
                **kw,
            )
            .fit(frame, outcome="Y", treatment="A", covariates=list(cov), **known)
            .single()
        )
    frame, t, p, q, l, g = c._longitudinal(
        "two_stochastic" if thin else "policy_pair", rng, 3000
    )
    if thin == 1:
        frame["Y"] = rng.binomial(
            1, np.array([[0.56, 0.014], [0.024, 0.22]])[frame.A1, frame.A2]
        )
    return c.LTMLE(
        p,
        reference="zero",
        n_folds=2,
        repeats=3,
        simultaneous=False,
        random_state=seed,
        outcome_learner=q,
        pseudo_learner=l,
        treatment_learner=g,
    ).fit(
        frame,
        outcome="Y",
        treatment=("A1", "A2"),
        baseline=("W",),
        time_varying=((), ("L2",)),
    )


def hits(x, truth):
    lo, hi = x.ci
    assert x.supplies_inference and np.isfinite([lo, hi, x.pvalue]).all()
    return int(lo <= truth <= hi)


def run(j, n):
    start = time.process_time()
    stats = {}
    for i in range(n):
        draws.clear()
        f = fresh(i, j, 2)
        for k, e in f.estimates.items():
            if not k.startswith("ate"):
                continue
            truth = (0, 0, .002 if "[rule vs" in k else -.002, .000126)[j]
            parts = [r.estimates[k] for r in f.repeats]
            ts = ([addition(d, one=2 if "[s " in k else 1) for d in draws]
                  if j < 2 else [p._added for p in parts])
            assert len(ts) == len(parts)
            base = [p.variance + (p.psi-e.psi)**2 for p in parts]
            assert np.isclose(np.median(base), e.variance, atol=1e-15, rtol=1e-10)
            v = np.median(np.add(base, ts))
            cases = [("median", e, v, max(ts))]
            if j < 2:
                cases.append(("first", parts[0], parts[0].variance+ts[0], ts[0]))
            for name, x, variance, t in cases:
                skew = replace(x, skew_interval=True)
                full = replace(skew, variance=variance)
                counts = stats.setdefault((k, name), Counter())
                counts.update(shown=1, main=hits(x, truth), skew=hits(skew, truth),
                              repair=hits(full, truth), any_T=int(t > 0))
    for key, row in stats.items():
        print(j, *key, dict(row))
    print(j, "CPU s/draw", round((time.process_time()-start)/n, 4), flush=True)


if __name__ == "__main__":
    import psutil
    for j in range(4):
        run(j, 120)
    print("peak MiB", round(psutil.Process().memory_info().peak_wset/2**20))

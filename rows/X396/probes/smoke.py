"""Cost and reachability for the proposed screen, separate seed root."""

import time
from dataclasses import replace

import numpy as np
import pandas as pd
from cleverly.interventions import Stochastic
from reproduce import TMLE, AdaptiveIPTW, Rule, Static, c, laws
from trial import addition, draws


def fresh(i, j, thin):
    rng = np.random.default_rng([39638401, i, j, thin])
    seed = int(rng.integers(1, 2**30))
    if j < 2:
        n = 4000
        S = rng.binomial(1, 0.25 if thin else 0.5, n)
        A = rng.binomial(1, 0.1, n)
        Y = rng.binomial(1, np.where(S, 0.1 if thin else 0.3, 0.2))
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
        if thin:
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
    if thin:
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


if __name__ == "__main__":
    import psutil

    for j in range(4):
        for thin in range(2):
            start = time.process_time()
            for i in range(3):
                draws.clear()
                f = fresh(i, j, thin)
                for k, e in f.estimates.items():
                    if not k.startswith("ate"):
                        continue
                    parts = [r.estimates[k] for r in f.repeats]
                    assert e.supplies_inference
                    t = (
                        [addition(d, one=2 if "[s " in k else 1) for d in draws]
                        if draws
                        else [r._added for r in parts]
                    )
                    v = np.median(
                        [
                            a.variance + b + (a.psi - e.psi) ** 2
                            for a, b in zip(parts, t)
                        ]
                    )
                    z = replace(e, variance=v, skew_interval=True)
                    assert np.isfinite([*z.ci, z.pvalue]).all()
                    if draws:
                        z = replace(
                            parts[0],
                            variance=parts[0].variance + t[0],
                            skew_interval=True,
                        )
                        assert np.isfinite([*z.ci, z.pvalue]).all()
            print(
                j,
                thin,
                (time.process_time() - start) / 3,
                psutil.Process().memory_info().peak_wset / 2**20,
                flush=True,
            )

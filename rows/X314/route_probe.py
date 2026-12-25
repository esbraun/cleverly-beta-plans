"""Reviewer's probe: which routes still return their fits.

Usage: route_probe.py LIBRARY DRAWS OUT.jsonl WORKERS
Kinds: the registered fits of canonical-drtmle, mar-drtmle, multi-arm-mar-drtmle and
composite-missing-drtmle on their first DRAWS draws, and ordinary data with one guard.
Set the BLAS thread variables to 1.
"""

import json
import sys
import warnings
from multiprocessing import get_context

L = sys.argv[1]
sys.path[:0] = [L + "/src", L]
KINDS = [
    "mar",
    "multimar",
    "comp:binary_observational_mar",
    "comp:binary_mar_outcome_and_treatment",
    "canon:both_correct",
    "canon:outcome_correct",
    "canon:treatment_correct",
    "ord_g_only",
    "ord_Q_only",
]


def job(k):
    warnings.simplefilter("ignore")
    import cleverly
    import numpy as np

    assert cleverly.__file__.startswith(L)
    kind, i = k
    try:
        if kind in ("mar", "multimar"):
            if kind == "mar":
                from tests.studies import canonical_mar_drtmle as c
            else:
                from tests.studies import canonical_multi_arm_mar_drtmle as c
            sc = c.SCENARIO if hasattr(c, "SCENARIO") else list(c.STUDY.scenarios)[0]
            f, t = c.draw_scenario(sc, c.STUDY.n, i)
            r = c.fit_cleverly(f)
        elif kind.startswith("comp:"):
            from tests.studies import canonical_composite_drtmle as c

            sc = kind[5:]
            f, t = c.draw_scenario(sc, c.STUDY.n, i)
            r = c.fit_cleverly(f, c.LAWS[sc])
        elif kind.startswith("canon:"):
            from tests.studies import canonical_drtmle as c

            sc = kind[6:]
            f, t = c.draw_scenario(sc, 3000, i)
            r = c.fit_cleverly(f, sc)
        else:
            import pandas as pd
            from cleverly.estimators import DRTMLE
            from scipy.special import expit
            from sklearn.linear_model import (
                LinearRegression as LN,
            )
            from sklearn.linear_model import (
                LogisticRegression as LR,
            )

            n = 2000
            g = np.random.default_rng(970000 + i)
            w = g.standard_normal((n, 3))
            a = g.binomial(1, expit(w @ [0.8, 0.4, -0.4]))
            y = g.binomial(1, expit(-0.3 + 0.5 * a + w @ [0.6, -0.4, 0.3])).astype(
                float
            )
            f = pd.DataFrame(w, columns=["w1", "w2", "w3"]).assign(A=a, Y=y)
            kw = (
                dict(guard=("g",))
                if kind == "ord_g_only"
                else dict(guard=("Q",))
                if kind == "ord_Q_only"
                else {}
            )
            m = DRTMLE(
                estimands=("ate", "ey1"),
                cross_fit=True,
                random_state=980000 + i,
                outcome_learner=LR(C=1e4, max_iter=1000),
                treatment_learner=LR(C=1e4, max_iter=1000),
                reduced_outcome_learner=LN(),
                reduced_mechanism_residual_learner=LN(),
                **kw,
            )
            r = m.fit(
                f, treatment="A", outcome="Y", covariates=["w1", "w2", "w3"]
            ).single()
    except cleverly.CleverlyError as e:
        rec = getattr(e, "record", None)
        d = rec.detail if rec else {}
        return dict(
            sc=kind,
            i=i,
            reason=rec.reason if rec else type(e).__name__ + str(e)[:200],
            step=str(d.get("step"))
            + " "
            + str(d.get("component"))
            + " "
            + str(d.get("equation")),
            scale=str(d.get("scale")),
            score=str(d.get("score")),
        )
    fm = next(iter(r.repeats[0].fluctuations.values()))
    return dict(
        sc=kind,
        i=i,
        exit=str(fm.reduction.exit_reason),
        conv=bool(fm.reduction.converged),
        out={
            n: [
                float(v)
                for v in (
                    r[n].psi,
                    r[n].std_error,
                    *(r[n].ci if r[n].ci is not None else (float("nan"),) * 2),
                )
            ]
            for n in list(r.estimates)
        },
    )


if __name__ == "__main__":
    ks = KINDS
    with get_context("spawn").Pool(int(sys.argv[4])) as P, open(sys.argv[3], "a") as fo:
        for r in P.imap_unordered(
            job, [(s, i) for i in range(int(sys.argv[2])) for s in ks]
        ):
            fo.write(json.dumps(r) + "\n")
            fo.flush()

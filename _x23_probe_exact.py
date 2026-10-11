"""X23: probe the composite fits on the exact laws (oracle, drifts, mutations)."""

import time
import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.estimators import DRTMLE, TMLE
from cleverly.estimators.tmle import correction_parts
from tests import discrete_law_composite as dl
from tests.studies.mar_arm_indexed_laws import LawOutcome, LawResponse, LawTreatment

assert "beta-x23" in cleverly.__file__
warnings.simplefilter("ignore")


def fit(law, *, guard=("Q", "g"), reduction="univariate", mu=None, g=None, recorded=None, weights=False, engine=DRTMLE):
    oracle = law.law()
    kw = dict(
        cross_fit=False,
        outcome_learner=LawOutcome(oracle, mu=mu),
        treatment_learner=LawTreatment(oracle, g=g),
        missingness_learner=LawResponse(oracle, recorded=recorded),
        estimands=("ey0", "ey1", "ate", "rr", "or") if law.k == 2 else ("ey", "ate", "rr", "or"),
        simultaneous=False,
        g_bounds=(0.01, 0.99),
        nuisance_bound=0.01,
        tol=1e-10,
        random_state=0,
    )
    if engine is DRTMLE:
        kw.update(
            guard=guard,
            reduction=reduction,
            reduced_outcome_learner=LinearRegression(),
            reduced_treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
            max_outer=40,
        )
    return engine(**kw).fit(
        law.frame(),
        outcome="Y",
        treatment="A",
        covariates=["W"],
        delta="Delta",
        treatment_delta="DeltaA",
        weights="weight" if weights else None,
    ).single()


for key, law in dl.LAWS.items():
    names = law.names()
    for label, kwargs in [
        ("oracle_tmle", dict(engine=TMLE)),
        ("oracle_dr", dict()),
        ("oracle_dr_w", dict(weights=True)),
        ("Qdrift_dr", dict(mu=1 - law.q)),
        ("Qdrift_dr_Q", dict(mu=1 - law.q, guard=("Q",))),
        ("Qdrift_dr_g", dict(mu=1 - law.q, guard=("g",))),
        ("Qdrift_dr_biv", dict(mu=1 - law.q, reduction="bivariate")),
        ("Qdrift_tmle", dict(mu=1 - law.q, engine=TMLE)),
        ("gdrift_dr", dict(g=law.wrong_g, recorded=law.wrong_recorded)),
        ("both_dr", dict(mu=1 - law.q, g=law.wrong_g, recorded=law.wrong_recorded)),
        ("both_tmle", dict(engine=TMLE, mu=1 - law.q, g=law.wrong_g, recorded=law.wrong_recorded)),
    ]:
        t0 = time.time()
        res = fit(law, **kwargs)
        weighted = kwargs.get("weights", False)
        err = max(abs(res.estimates[n].psi - law.truth(n, weighted=weighted)) for n in names)
        extra = ""
        fl = res.repeats[0].fluctuations["mean"]
        if fl.reduction is not None:
            from cleverly.estimators.composite import targeting_inputs

            data, nuis = targeting_inputs(res)
            parts = correction_parts(data, nuis, fl, fl.targeted, nuis.scaler.scale(data.outcome))
            dg = max(float(np.max(np.abs(parts.d_g[a]))) for a in data.arm_codes)
            dq = max(float(np.max(np.abs(parts.d_q[a]))) for a in data.arm_codes)
            chk = res.diagnostics.corrections()
            extra = f"dg={dg:.3g} dq={dq:.3g} check={chk.passed} exit={fl.reduction.exit_reason} rounds={len(fl.reduction.trace)}"
        if label.startswith("oracle"):
            cells = law.cell_of_row()
            ic_err = 0.0
            if not weighted:
                for n in names:
                    rep = np.asarray(res.estimates[n].influence_curve)
                    per = np.array([rep[np.flatnonzero(cells == p)[0]] for p in range(len(law.support))])
                    ic_err = max(ic_err, float(np.max(np.abs(per - law.eif(n)))))
            extra += f" ic_err={ic_err:.2e}"
        print(f"{key:5s} {label:14s} maxerr={err:.3e} {extra} ({time.time()-t0:.1f}s)")

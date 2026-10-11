"""X15 implementation review probe 1: point-treatment readers and refusals."""

from __future__ import annotations

import traceback
import warnings

import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.data import CausalData
from cleverly.estimators import CTMLE, DRTMLE, TMLE

print("cleverly from", cleverly.__file__)
warnings.simplefilter("ignore")


def frame(n=400, seed=3):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.binomial(1, 0.5, size=n).astype(float)
    g1 = np.where(w2 == 1, 0.7, 0.25)
    a = rng.binomial(1, g1).astype(float)
    y = rng.binomial(1, expit(-0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 0.8 * a * w2)).astype(float)
    return pd.DataFrame({"W1": w1, "W2": w2, "A": a, "Y": y, "p0": 1 - g1, "p1": g1})


ROLES = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2"]}
COLS = {0.0: "p0", 1.0: "p1"}


def learners():
    return {
        "outcome_learner": LogisticRegression(max_iter=1000),
        "treatment_learner": LogisticRegression(max_iter=1000),
    }


def run(name, fn):
    print(f"--- {name}")
    try:
        out = fn()
        print("OK", out)
    except Exception as exc:  # noqa: BLE001
        print("RAISED", type(exc).__name__, str(exc)[:400])


f = frame()

# 1. CTMLE refusal (estimator path), with default cross_fit
run(
    "ctmle default",
    lambda: CTMLE(estimands=("ate",), **learners()).fit(f, **ROLES, treatment_probabilities=COLS),
)

# 2. TMLE bootstrap with known
run(
    "tmle bootstrap",
    lambda: TMLE(cross_fit=False, n_bootstrap=20, estimands=("ate",), random_state=1, **learners())
    .fit(f, **ROLES, treatment_probabilities=COLS)
    .single()
    .estimates["ate"],
)

# 3. DRTMLE bootstrap with known
run(
    "drtmle bootstrap",
    lambda: DRTMLE(
        cross_fit=False,
        n_bootstrap=10,
        guard=("Q", "g"),
        estimands=("ate",),
        random_state=1,
        reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=LogisticRegression(max_iter=1000),
        **learners(),
    )
    .fit(f, **ROLES, treatment_probabilities=COLS)
    .single()
    .estimates["ate"],
)

# 4. ATT with a value at 0.02 and auto bounds at n=400 -> refused?
f2 = f.copy()
f2.loc[0, "p1"] = 0.98
f2.loc[0, "p0"] = 0.02
run(
    "att bound 0.02",
    lambda: TMLE(cross_fit=False, estimands=("att",), **learners()).fit(
        f2, **ROLES, treatment_probabilities=COLS
    ),
)
run(
    "ate bound 0.02 auto n=400",
    lambda: TMLE(cross_fit=False, estimands=("ate",), **learners()).fit(
        f2, **ROLES, treatment_probabilities=COLS
    ),
)

# 5. Incremental known with estimands
from cleverly.interventions import Incremental  # noqa: E402

run(
    "incremental known",
    lambda: {
        k: (v.psi, v.std_err)
        for k, v in TMLE(cross_fit=False, incremental=[Incremental(2.0)], **learners())
        .fit(f, **ROLES, treatment_probabilities=COLS)
        .single()
        .estimates.items()
    },
)

# 6. Policies (point MTP) with known
from cleverly.interventions import Shift  # noqa: E402

run(
    "policies with known (binary)",
    lambda: TMLE(cross_fit=False, policies=[Shift(1.0)], **learners()).fit(
        f, **ROLES, treatment_probabilities=COLS
    ),
)

# 7. Simulated confounding records drop
from cleverly.sensitivity import simulated_confounding  # noqa: E402


def simconf():
    res = TMLE(cross_fit=False, estimands=("ate",), **learners()).fit(
        f, **ROLES, treatment_probabilities=COLS
    ).single()
    out = simulated_confounding(res, "ate", treatment_strengths=[0.0, 0.5], outcome_strengths=[0.5], n_simulations=2, random_state=0)
    return out.known_mechanism_dropped, [line for line in out.population_lines if "mechanism" in line] if hasattr(out, "population_lines") else None


run("simulated confounding", simconf)

# 8. Positivity report & nuisance diagnostics
from cleverly.sensitivity import positivity_report  # noqa: E402


def posrep():
    res = TMLE(cross_fit=False, estimands=("ate",), **learners()).fit(
        f, **ROLES, treatment_probabilities=COLS
    ).single()
    rep = positivity_report(res)
    return rep.treatment_mechanism, rep.summary().splitlines()[2]


run("positivity report", posrep)

# 9. weights with known
f3 = f.assign(wt=1.0 + f["W2"])
run(
    "weights + known",
    lambda: TMLE(cross_fit=False, estimands=("ate",), **learners())
    .fit(f3, **ROLES, weights="wt", treatment_probabilities=COLS)
    .single()
    .estimates["ate"]
    .psi,
)

# 10. strata + known, cluster id + known
f4 = f.assign(cl=np.arange(len(f)) // 4)
run(
    "id + known cv",
    lambda: TMLE(cross_fit=True, n_folds=3, estimands=("ate",), **learners())
    .fit(f4, **ROLES, id="cl", treatment_probabilities=COLS)
    .single()
    .estimates["ate"]
    .psi,
)

# 11. fold targeting & cv_evaluation
run(
    "fold scheme",
    lambda: TMLE(cross_fit=True, n_folds=3, targeting_scheme="fold", estimands=("ate",), **learners())
    .fit(f, **ROLES, treatment_probabilities=COLS)
    .single()
    .estimates["ate"]
    .psi,
)

# 12. retarget on known
def retarget_probe():
    res = TMLE(cross_fit=False, estimands=("ate",), **learners()).fit(
        f, **ROLES, treatment_probabilities=COLS
    ).single()
    return type(res.nuisance.propensity).__name__, res.summary().count("known")


run("summary/propensity type", retarget_probe)

# 13. intermediate (CDE) with known
f5 = f.assign(Z=np.random.default_rng(0).binomial(1, 0.5, len(f)).astype(float))
run(
    "intermediate + known",
    lambda: list(
        TMLE(cross_fit=False, estimands=("ate",), **learners(), intermediate_learner=LogisticRegression())
        .fit(f5, **ROLES, intermediate="Z", treatment_probabilities=COLS)
        .keys()
    ),
)

# 14. A frame where probabilities columns are given but covariates=None
run(
    "covariates None excludes p cols",
    lambda: CausalData.from_frame(f, outcome="Y", treatment="A", treatment_probabilities=COLS).covariate_names,
)

# 15. string levels
fs = f.assign(A=np.where(f["A"] == 1, "active", "placebo"))
run(
    "string levels mapping",
    lambda: CausalData.from_frame(
        fs, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities={"active": "p1", "placebo": "p0"}
    ).known_treatment.values[:3],
)
run(
    "int keys on float levels",
    lambda: CausalData.from_frame(
        f, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_probabilities={0: "p0", 1: "p1"}
    ).known_treatment.values[:2],
)

# 16. randomized=True + known on DRTMLE with delta
fm = f.assign(Ym=np.where(np.random.default_rng(2).random(len(f)) < 0.15, np.nan, f["Y"]))
run(
    "drtmle delta known",
    lambda: DRTMLE(
        cross_fit=False,
        guard=("Q", "g"),
        estimands=("ate",),
        reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=LogisticRegression(),
        **learners(),
    )
    .fit(fm, outcome="Ym", treatment="A", covariates=["W1", "W2"], treatment_probabilities=COLS)
    .single()
    .extra.get("missing_data"),
)

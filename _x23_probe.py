"""X23 plan-review probe: which compositions do the shipped missing-outcome TMLE and the
complete-data DRTMLE accept today?  Read-only; nothing is written into the worktree."""

import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

import cleverly
from cleverly.datasets import make_missing_outcome, make_linear_ate
from cleverly.estimators import DRTMLE, TMLE
from cleverly.exceptions import CapabilityError, DataError

print("cleverly from", cleverly.__file__)
assert "beta-x23" in cleverly.__file__

missing, _ = make_missing_outcome(n=400, seed=4)
complete, _ = make_linear_ate(n=400, seed=2)
rng = np.random.default_rng(0)
for frame in (missing, complete):
    frame["wt"] = rng.uniform(0.5, 1.5, len(frame))
    frame["cid"] = rng.integers(0, 40, len(frame))
    frame["S"] = rng.integers(0, 2, len(frame))

covs = [c for c in missing.columns if c.startswith("W")]
ccovs = [c for c in complete.columns if c.startswith("W")]
print("missing columns", list(missing.columns))


def learners(**kw):
    kw.setdefault("estimands", ["ey0", "ey1", "ate"])
    return dict(
        outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=1000),
        missingness_learner=LogisticRegression(max_iter=1000),
        cross_fit=False,
        simultaneous=False,
        random_state=0,
        **kw,
    )


def probe(label, fn):
    try:
        out = fn()
        try:
            names = list(out.estimates)
        except Exception:
            names = type(out).__name__
        print(f"OK      {label}: {names}")
    except CapabilityError as e:
        print(f"REFUSED {label}: {str(e)[:160]}")
    except DataError as e:
        print(f"DATAERR {label}: {str(e)[:160]}")
    except Exception as e:  # noqa: BLE001
        print(f"ERROR   {label}: {type(e).__name__}: {str(e)[:160]}")


# --- shipped missing-outcome TMLE (in sample) ---
probe("TMLE delta=", lambda: TMLE(**learners()).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= weights=", lambda: TMLE(**learners()).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta", weights="wt"))
probe("TMLE delta= id=", lambda: TMLE(**learners()).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta", id="cid"))
probe("TMLE delta= strata=", lambda: TMLE(**learners()).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta", strata=["S"]))
probe("TMLE delta= repeats=2", lambda: TMLE(**learners(repeats=2)).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= att", lambda: TMLE(**dict(learners(), estimands=["att"])).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= ey_obs", lambda: TMLE(**dict(learners(), estimands=["ey_obs"])).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= par", lambda: TMLE(**dict(learners(), estimands=["par"])).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= n_bootstrap=5", lambda: TMLE(**learners(n_bootstrap=5)).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("TMLE delta= screen_treatment", lambda: TMLE(**learners(screen_treatment=True)).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))

# --- complete-data DRTMLE ---
probe("DRTMLE complete", lambda: DRTMLE(**learners()).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete weights=", lambda: DRTMLE(**learners()).fit(complete, outcome="Y", treatment="A", covariates=ccovs, weights="wt"))
probe("DRTMLE complete id=", lambda: DRTMLE(**learners()).fit(complete, outcome="Y", treatment="A", covariates=ccovs, id="cid"))
probe("DRTMLE complete strata=", lambda: DRTMLE(**learners()).fit(complete, outcome="Y", treatment="A", covariates=ccovs, strata=["S"]))
probe("DRTMLE complete repeats=2", lambda: DRTMLE(**learners(repeats=2)).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete guard=('Q',)", lambda: DRTMLE(**learners(guard=("Q",))).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete guard=('g',)", lambda: DRTMLE(**learners(guard=("g",))).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete bivariate", lambda: DRTMLE(**learners(reduction="bivariate")).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete n_bootstrap=5", lambda: DRTMLE(**learners(n_bootstrap=5)).fit(complete, outcome="Y", treatment="A", covariates=ccovs))
probe("DRTMLE complete screen_treatment", lambda: DRTMLE(**learners(screen_treatment=True)).fit(complete, outcome="Y", treatment="A", covariates=ccovs))

# --- shipped randomized missing-outcome DRTMLE: id= ---
probe("DRTMLE delta= randomized id=", lambda: DRTMLE(**learners(randomized=True)).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta", id="cid"))
probe("DRTMLE delta= randomized repeats=2", lambda: DRTMLE(**learners(randomized=True, repeats=2)).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))
probe("DRTMLE delta= guard=()", lambda: DRTMLE(**learners(guard=())).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta"))

# --- the NaN treatment today ---
nan_frame = missing.copy()
nan_frame.loc[nan_frame.index[:30], "A"] = np.nan
probe("TMLE NaN treatment today", lambda: TMLE(**learners()).fit(nan_frame, outcome="Y", treatment="A", covariates=covs, delta="Delta"))

# --- fit object attributes the composite will need ---
fit = TMLE(**learners()).fit(missing, outcome="Y", treatment="A", covariates=covs, delta="Delta")
r = fit.single() if hasattr(fit, "single") else fit
print("missing-outcome TMLE propensity simplex:", r.nuisance.propensity.simplex, r.nuisance.propensity.values.shape)
print("missingness shape:", None if r.nuisance.missingness is None else np.asarray(r.nuisance.missingness).shape)
print("fit type", type(fit).__name__, "result type", type(r).__name__)

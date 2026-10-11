"""X17 one-off: dump every shipped OAT / C-TMLE path for an exact pre/post comparison.

Usage (from the X17 worktree with its own venv):
    python _x17_bitid.py <out.pkl>            # record
    python _x17_bitid.py <out.pkl> compare    # recompute and compare with np.array_equal

After the X17 edit, plain ``strategy="oat"`` subjects built here pass ``oat_design="shared"``
when the constructor accepts it; the study modules pin it themselves.
"""

from __future__ import annotations

import inspect
import pickle
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

warnings.simplefilter("ignore")
import cleverly  # noqa: E402
from cleverly.estimators import CTMLE, TMLE  # noqa: E402

assert "beta-x17" in cleverly.__file__, cleverly.__file__

HAS_DESIGN = "oat_design" in inspect.signature(CTMLE.__init__).parameters


def oat(**kw):
    if HAS_DESIGN:
        kw.setdefault("oat_design", "shared")
    return CTMLE(strategy="oat", **kw)


def frame(n=400, seed=7, arms=2, missing=False):
    rng = np.random.default_rng(seed)
    w1 = rng.normal(size=n)
    w2 = rng.binomial(1, 0.5, size=n).astype(float)
    w3 = rng.uniform(-1, 1, size=n)
    if arms == 2:
        g = np.where(w2 == 1, 0.7, 0.25)
        a = rng.binomial(1, g).astype(float)
    else:
        p = np.where(w2[:, None] == 1, [0.4, 0.4, 0.2], [0.2, 0.3, 0.5])
        a = np.array([rng.choice(3, p=row) for row in p]).astype(float)
    eta = -0.5 + 0.8 * a + 0.9 * w1 - 0.6 * w1**2 + 0.5 * w2 + 0.8 * a * w2 + 0.7 * a * w3
    y = rng.binomial(1, 1 / (1 + np.exp(-eta))).astype(float)
    out = pd.DataFrame({"W1": w1, "W2": w2, "W3": w3, "A": a, "Y": y})
    if missing:
        d = rng.binomial(1, 1 / (1 + np.exp(-(1.0 + 0.4 * w1)))).astype(float)
        out["Delta"] = d
        out.loc[d == 0, "Y"] = np.nan
    out["wt"] = 1.0 + 0.5 * (w1 > 0)
    out["S"] = (w3 > 0).astype(float)
    return out


ROLES = {"outcome": "Y", "treatment": "A", "covariates": ["W1", "W2", "W3"]}


def L(**extra):
    base = {
        "outcome_learner": LogisticRegression(max_iter=1000),
        "treatment_learner": LogisticRegression(max_iter=1000),
        "random_state": 1,
        "simultaneous": False,
        "estimands": ["ey", "ate", "rr", "or"],
    }
    base.update(extra)
    return base


F2 = frame()
F3 = frame(arms=3, seed=8)
FM = frame(missing=True, seed=9)


def dump(result):
    out = {}
    for name, e in result.estimates.items():
        out[f"est:{name}:psi"] = np.array([float(e.psi)])
        out[f"est:{name}:plugin_se"] = np.array([float(e.plugin_std_error)])
        out[f"est:{name}:ic"] = np.asarray(e.influence_curve, dtype=float).copy()
        out[f"est:{name}:status"] = np.array([str(e.inference)])
        if getattr(e, "bootstrap", None) is not None:
            out[f"est:{name}:boot_draws"] = np.asarray(e.bootstrap.draws, dtype=float).copy()
            out[f"est:{name}:boot_inferential"] = np.array([bool(e.bootstrap.inferential)])
    for r, rep in enumerate(result.repeats):
        nz = rep.nuisance
        out[f"rep{r}:g"] = np.asarray(nz.propensity.values, dtype=float).copy()
        out[f"rep{r}:q_obs"] = np.asarray(nz.outcome.observed, dtype=float).copy()
        for arm, values in nz.outcome.arms.items():
            out[f"rep{r}:q_arm{arm}"] = np.asarray(values, dtype=float).copy()
    return out


def fit(est, data, **roles):
    return est.fit(data, **{**ROLES, **roles}).single()


def builds():
    b = {
        # plain OAT paths (shared after the edit)
        "oat_in_sample": lambda: fit(oat(cross_fit=False, **L()), F2),
        "oat_cross_fit": lambda: fit(oat(n_folds=5, **L()), F2),
        "oat_ey1_only": lambda: fit(oat(cross_fit=False, **L(estimands=["ey1"])), F2),
        "oat_all_estimands": lambda: fit(
            oat(
                cross_fit=False,
                **L(estimands=["ey", "ate", "rr", "or", "ey_obs", "par", "paf"]),
            ),
            F2,
        ),
        "oat_weights": lambda: fit(oat(n_folds=5, **L()), F2, weights="wt"),
        "oat_weights_in_sample": lambda: fit(oat(cross_fit=False, **L()), F2, weights="wt"),
        "oat_delta": lambda: fit(oat(cross_fit=False, **L()), FM, delta="Delta"),
        "oat_strata": lambda: fit(oat(cross_fit=False, **L()), F2, strata=["S"], covariates=["W1", "W2", "W3", "S"]),
        "oat_repeats": lambda: fit(oat(n_folds=3, repeats=3, **L()), F2),
        "oat_three_arm": lambda: fit(
            oat(cross_fit=False, **L(estimands=["ey", "ate"])), F3
        ),
        "oat_three_arm_cf": lambda: fit(
            oat(n_folds=5, **L(estimands=["ey", "ate", "rr"])), F3
        ),
        "oat_bootstrap": lambda: fit(oat(cross_fit=False, n_bootstrap=10, **L()), F2),
        "oat_one_step": lambda: fit(oat(cross_fit=False, targeting="one_step", **L()), F2),
        "oat_linear": lambda: fit(
            oat(cross_fit=False, **L(outcome_learner=LinearRegression(), estimands=["ey", "ate"])),
            F2.assign(Y=F2["W1"] + F2["A"] + np.random.default_rng(0).normal(size=len(F2))),
        ),
        "tmle_bootstrap": lambda: fit(TMLE(cross_fit=False, n_bootstrap=10, **L()), F2),
        # selector paths
        "greedy_in_sample": lambda: fit(CTMLE(cross_fit=False, **L()), F2),
        "greedy_cf": lambda: fit(CTMLE(n_folds=3, **L()), F2),
        "ordered": lambda: fit(CTMLE(strategy="ordered", cross_fit=False, **L()), F2),
        "discrete": lambda: fit(
            CTMLE(strategy="discrete", candidates=[["W1"], ["W1", "W2"]], cross_fit=False, **L()),
            F2,
        ),
        "discrete_full": lambda: fit(
            CTMLE(strategy="discrete", candidates=[["W1", "W2", "W3"]], cross_fit=False, **L()),
            F2,
        ),
    }
    # registered study subjects
    from tests.studies import (
        canonical_ctmle_oat,
        canonical_multi_arm_ctmle_oat,
        ctmle_oat_properties,
        multi_arm_ctmle_oat_properties,
    )

    for module in (canonical_ctmle_oat, canonical_multi_arm_ctmle_oat):
        for scenario in module.STUDY.scenarios:

            def primary(module=module, scenario=scenario):
                data, _ = module.draw_scenario(scenario, module.STUDY.n, 0)
                return module.fit_cleverly(data, scenario)

            b[f"{module.__name__.rsplit('.', 1)[1]}:{scenario}"] = primary
    for module in (ctmle_oat_properties, multi_arm_ctmle_oat_properties):
        for cell in module.cells():

            def prop(module=module, cell=cell):
                n = min(cell.n, 4000)
                if hasattr(cell.dgp, "sample"):
                    data, _ = cell.dgp.sample(n, seed=cell.seed)
                else:
                    data, _ = cell.dgp(n, cell.seed)
                return module._estimator(cell)().fit(data, **cell.fit_kwargs).single()

            b[f"{module.__name__.rsplit('.', 1)[1]}:{cell.property}/{cell.cell}"] = prop
    return b


def main():
    path = sys.argv[1]
    compare = len(sys.argv) > 2 and sys.argv[2] == "compare"
    record = {}
    for name, build in builds().items():
        try:
            record[name] = dump(build())
        except Exception as exc:  # recorded too: a refusal must stay a refusal
            record[name] = {"error": np.array([f"{type(exc).__name__}: {exc}"])}
        print(name, "ok" if "error" not in record[name] else record[name]["error"][0][:120], flush=True)
    if not compare:
        with open(path, "wb") as handle:
            pickle.dump(record, handle)
        print("recorded", len(record))
        return
    with open(path, "rb") as handle:
        base = pickle.load(handle)
    bad = 0
    for name, arrays in base.items():
        now = record.get(name)
        if now is None:
            print("MISSING", name)
            bad += 1
            continue
        for key, value in arrays.items():
            if key.endswith(":status") and HAS_DESIGN:
                pass
            other = now.get(key)
            if other is None or not np.array_equal(value, other):
                print("DIFF", name, key)
                bad += 1
        extra = set(now) - set(arrays)
        if extra:
            print("EXTRA", name, sorted(extra))
    print("differences:", bad)


if __name__ == "__main__":
    main()

import dataclasses
import warnings, sys, hashlib, pickle
import numpy as np
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal import (
    ParametricGFormula as GF,
    LTMLE,
    IPSI,
    SDR,
    SequentialGComputation,
    SequentialIPW,
    DynamicRegimen,
)
from cleverly.interventions import Incremental
from cleverly.learners import GLM
from tests.unit.test_gformula_policy_tilt import panel, drawn, share_of


def quarter(h):
    return share_of(0.25, h)


p = drawn(quarter, "quarter")
t = Incremental(2.0)
u = Incremental(0.5)


def public(x):
    if dataclasses.is_dataclass(x):
        return {
            f.name: public(getattr(x, f.name))
            for f in dataclasses.fields(x)
            if not f.name.startswith("_")
        }
    if isinstance(x, dict):
        return {k: public(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return tuple(map(public, x))
    return x


def digest(x):
    return hashlib.sha256(pickle.dumps(x, protocol=5)).hexdigest()


def run(case, cls=GF, mode=""):
    d = panel()
    d["group"] = d.index // 3
    d["weight"] = 1 + d.W
    roles = dict(
        treatment=["A", "B"], baseline=["W"], time_varying=[[], ["L"]], outcome="Y"
    )
    kw = dict(
        random_state=173,
        simultaneous=False,
        treatment_learner=GLM(),
        outcome_learner=GLM(),
    )
    if cls is GF:
        kw["n_draws"] = 12
    else:
        kw.update(n_folds=1, pseudo_learner=GLM())
    if cls is SequentialIPW:
        kw.pop("pseudo_learner")
    if cls is SequentialIPW:
        kw.pop("outcome_learner")
    rules = {
        "mixed": (p, t),
        "policy": (p, p),
        "static": (1, 0),
        "late": (1, t),
        "early": (u, 0),
    }.get(case, (t, u))
    plans = {"q": DynamicRegimen("q", rules)}
    if case == "many":
        plans["other"] = DynamicRegimen("other", (p, p))
    if case in ("known", "knownboot"):
        roles["treatment_probabilities"] = np.column_stack(
            [np.full(len(d), 1 / 3), (1 + d.L) / 3]
        )
    if mode == "censor" or case in ("censor", "missing", "combined"):
        d["C"] = 1
        d["D"] = (d.index % 13 != 0).astype(int)
        d.loc[d.D == 0, "Y"] = np.nan
        if case != "missing":
            roles["censoring"] = ["C", "D"]
    if case == "survival":
        kw["hazard_learner"] = kw.pop("outcome_learner")
        d["E"] = (d.index % 17 == 0).astype(int)
        d.loc[d.E == 1, ["L", "B", "Y"]] = np.nan
        roles["outcome"] = ["E", "Y"]
    if mode == "weight" or case in ("weighted", "combined"):
        roles["weights"] = "weight"
    if mode in ("sample", "target"):
        roles.update(weights="weight", mechanism_law=mode)
    if mode == "cluster" or case in ("clusters", "combined"):
        roles["id"] = "group"
    if mode == "strata" or case == "strata":
        roles["strata"] = "group"
    if mode == "repeats" or case == "repeats":
        kw["repeats"] = 2
    if mode == "boot" or "boot" in case or case == "combined":
        kw["n_bootstrap"] = 3
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        est = cls(plans, **kw)
        r = est.fit(d, **roles)
        print(
            "BITS",
            case,
            cls.__name__,
            digest(public(r.estimates)),
            digest(
                [(k, v.psi_scaled, v.influence_curve_scaled) for k, v in r.fits.items()]
            ),
            digest([(x.category.__name__, str(x.message)) for x in w]),
            len(w),
            digest(r.to_frame().to_dict()),
            digest(str(r.summary())),
        )
    if case in ("static", "policy", "mixed", "many"):
        for k, v in r.fits.items():
            if case != "many" or k == "other":
                print("FULL", case, k, digest(v))
    print(case, cls.__name__, list(r.estimates))
    if cls != GF:
        print(r.diagnostics.support().to_frame().shape)
        return
    args = dict(
        estimand=next(iter(r.estimates)),
        tests=("subset",),
        n_replicates=3,
        random_state=173,
    )
    for name, fn in [
        ("support", lambda: r.diagnostics.support().to_frame()),
        ("all", r.diagnostics.run_all),
        ("assess", r.assess),
        ("summary", lambda: str(r.summary())),
        ("save", lambda: loads(dumps(r)).diagnostics.support()),
        ("plan", lambda: r.diagnostics.planned_refits(**args)),
        ("subset", lambda: r.diagnostics.refute(**args)),
        ("refit", lambda: est.refit(r.data, random_state=173).diagnostics.support()),
        ("replay", lambda: r.diagnostics.truncation_curve()),
    ]:
        try:
            z = fn()
            print(
                name,
                "ok",
                z.to_string(index=False)
                if name == "support" and case == "tilt"
                else "",
            )
        except Exception as e:
            print(name, type(e).__name__, str(e)[:145])


warnings.simplefilter("ignore")
if __name__ == "__main__":
    for case in (
        sys.argv[1:]
        or "tilt mixed policy missing censor many survival static early late known weighted clusters combined boot knownboot strata repeats".split()
    ):
        for cls in (
            [GF, LTMLE, IPSI, SDR, SequentialGComputation, SequentialIPW]
            if case in ("tilt", "known")
            else [GF]
        ):
            try:
                run(case, cls)
            except Exception as e:
                print(case, cls.__name__, type(e).__name__, str(e)[:180])

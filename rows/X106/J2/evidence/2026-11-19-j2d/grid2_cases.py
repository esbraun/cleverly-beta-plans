"""The fit builders of grid2.py as an importable module, with ``n_jobs`` (workers.py).

A copy of grid2.py's helpers and ``build`` (which ran the grids unchanged), plus the ``n_jobs`` key.
"""
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, SDR, LongitudinalData
from cleverly.interventions import Incremental
from cleverly.datasets import make_point_survival
from tfix import make

SEED = 20261114


def logistic():
    return LogisticRegression(max_iter=1000)


def settings(folds, hazard=False):
    kw = dict(outcome_learner=logistic() if hazard else GLM(family="binomial"), treatment_learner=logistic(),
              censoring_learner=logistic(), n_folds=folds, random_state=SEED, simultaneous=False,
              pseudo_learner=LinearRegression())
    if hazard:
        kw["survival_model"] = "hazard"
        del kw["pseudo_learner"]
    return kw


def static(R, T):
    regs = {"always": 1, "never": 0, "first": (1,) + (0,) * (T - 1), "last": (0,) * (T - 1) + (1,)}
    return dict(list(regs.items())[:R])


def tilts(R):
    return dict(list({"double": Incremental(2.0), "half": Incremental(0.5), "up": Incremental(1.5),
                      "down": Incremental(0.75)}.items())[:R])


def horizons(T, H):
    return list(range(T - H + 1, T + 1))


def Hs(T):
    return sorted({1, T // 2 or 1, T})


DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0)
frames = {}


def build_case(case, n):
    case = {**DEFAULTS, **case}
    est, T, R, folds, H, J, P, censor = (case[k] for k in ("est", "T", "R", "folds", "H", "J", "P", "censor"))
    if est == "hz_point":
        key = ("point", n, T, J, P)
        if key not in frames:
            frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, causes=J)
            extra = [f"X{k + 1}" for k in range(P - 2)]
            noise = np.random.default_rng([SEED, 5]).normal(size=(n, len(extra)))
            for k, name in enumerate(extra):
                frame[name] = noise[:, k]
            frames[key] = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                                              baseline=["W1", "W2"] + extra, grid=list(range(1, T + 1)))
        kw = settings(folds, hazard=True)
        kw["horizons"] = horizons(T, H)
        engine = LTMLE(static(R, 1) if R <= 2 else None, **kw)
        data = frames[key]
        return lambda: engine.fit(data)
    survival = est in ("ltmle_surv", "hz_back", "hz_path")
    key = (n, T, survival, censor, J, P)
    if key not in frames:
        frames[key] = make(n, T, survival=survival, censor=censor, causes=J, extra=P - 2)
    frame, tv = frames[key]
    if J == 2:
        outcome = {"event": tuple(f"Y{t}" for t in range(1, T + 1)), "other": tuple(f"D{t}" for t in range(1, T + 1))}
    else:
        outcome = [f"Y{t}" for t in range(1, T + 1)] if survival else "Y"
    cols = dict(outcome=outcome, treatment=[f"A{t}" for t in range(1, T + 1)],
                baseline=["W1", "W2"] + [f"X{k + 1}" for k in range(P - 2)],
                time_varying=[[] for _ in range(T)] if est == "hz_path" else tv)
    if censor:
        cols["censoring"] = [f"C{t}" for t in range(1, T + 1)]
    kw = settings(folds, hazard=est.startswith("hz_"))
    if est == "hz_back":
        kw.update(targeting="one_step", pseudo_learner=LinearRegression())
    if case["repeats"] > 1:
        kw["repeats"] = case["repeats"]
    if case["boot"]:
        kw["n_bootstrap"] = case["boot"]
    if case.get("n_jobs", 1) != 1:
        kw["n_jobs"] = case["n_jobs"]
    if survival:
        kw["horizons"] = horizons(T, H)
    cls = {"ltmle_eos": LTMLE, "ltmle_surv": LTMLE, "sdr": SDR, "ipsi": IPSI, "hz_back": LTMLE, "hz_path": LTMLE}[est]
    engine = cls(tilts(R) if est == "ipsi" else static(R, T), **kw)
    return lambda: engine.fit(frame, **cols)



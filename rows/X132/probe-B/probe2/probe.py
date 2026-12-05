"""Probe the P0-B cells the pilot did not measure (development only, own stream)."""
import json, sys, warnings, math
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from unittest import mock
import numpy as np
sys.path.insert(0, ".")
from tests.studies import _inverse_weight_longitudinal_laws as laws
from tests.studies import inverse_weight_calibration_longitudinal_pilot as P

STREAM = "x132-p0b2-probe"

def seed(label, i):
    return P.sample_seed(STREAM, label, i)

def ltmle(frame, g=None, r=None, learner="glm", ident=None):
    from cleverly.longitudinal import LTMLE
    declared = {} if g is None else {"treatment_probabilities": g, "censoring_probabilities": r}
    opts = {} if ident is None else {"id": ident}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return LTMLE(laws.regimens("LB0"), **P._learners(learner), n_folds=1 if g is not None else P.FOLDS,
                     g_bounds=laws.G_BOUNDS, q_bounds=None if g is not None else laws.Q_BOUNDS,
                     random_state=1).fit(frame, **laws.COLUMNS, **declared, **opts)

def ipsi(frame, g=None, r=None):
    from cleverly.interventions import Incremental
    from cleverly.longitudinal import IPSI
    from sklearn.linear_model import LinearRegression
    from cleverly.learners import GLM
    declared = {} if g is None else {"treatment_probabilities": g, "censoring_probabilities": r}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return IPSI([Incremental(1.0), Incremental(2.0)], outcome_learner=LinearRegression(),
                    pseudo_learner=LinearRegression(), treatment_learner=GLM(family="binomial"),
                    censoring_learner=GLM(family="binomial"), n_folds=1 if g is not None else P.FOLDS,
                    g_bounds=laws.G_BOUNDS, q_bounds=None if g is not None else laws.Q_BOUNDS, simultaneous=False, random_state=1).fit(frame, **laws.COLUMNS, **declared)

def findings(fit):
    reading = fit.diagnostics.nuisance_models().weight_calibration
    return {"family": int(reading.family_size), "any": any(t.finding for t in reading.tests),
            "found": sorted(t.name for t in reading.tests if t.finding)}

@contextmanager
def swapped(target):
    from cleverly.validation import _weight_calibration as iw
    real = iw._observed_moment
    def mutated(name, d, s, w, code):
        if name == target:
            count = int(code.max()) + 1
            return np.bincount(code, weights=w * (d / (1.0 - s) - 1.0), minlength=count)
        return real(name, d, s, w, code)
    with mock.patch.object(iw, "_observed_moment", mutated):
        yield

@contextmanager
def postlabel():
    from cleverly.validation import _weight_longitudinal as wl
    real = wl._observed_ratio_moment
    def mutated(name, rho, w, code):
        count = int(code.max()) + 1
        order = np.argsort(rho * w, kind="stable")
        post = np.empty_like(code)
        post[order] = np.minimum(np.arange(code.size) * count // code.size, count - 1)
        return real(name, rho, w, post)
    with mock.patch.object(wl, "_observed_ratio_moment", mutated):
        yield

def members(fit):
    from cleverly.validation import _weight_longitudinal as wl
    r = wl.longitudinal_members(fit, slopes=12, seed=7)
    return sorted(t.name for t in r.tests if t.finding)

def one(task):
    kind, i = task
    if kind == "ipsi_oracle":
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i)); return kind, findings(ipsi(f, g, r))
    if kind == "ipsi_glm_LB0":
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i)); return kind, findings(ipsi(f))
    if kind == "ipsi_glm_LB1":
        f, g, r = laws.simulate(laws.law("LB1", -2.0), 2000, seed(kind, i)); return kind, findings(ipsi(f))
    if kind == "seams":
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i)); fit = ltmle(f)
        base = members(fit)
        with swapped("treatment[2] arm 1 (always)"): sw = members(fit)
        with postlabel(): pl = members(fit)
        return kind, {"base": base, "swap": sw, "post": pl}
    if kind == "band_LB1":
        from cleverly.sensitivity import covariate_balance
        f, g, r = laws.simulate(laws.law("LB1", -2.0), 2000, seed(kind, i)); fit = ltmle(f)
        t = covariate_balance(fit, random_state=3)
        return kind, {"any": bool(t.findings), "rows": sorted({(x.diagnostic, x.exposure, x.covariate) for x in t.rows if x.finding}), "reference": t.reference}
    if kind == "band_LB0":
        from cleverly.sensitivity import covariate_balance
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i)); fit = ltmle(f)
        t = covariate_balance(fit, random_state=3)
        return kind, {"any": bool(t.findings), "reference": t.reference}
    if kind == "band_cluster":
        from cleverly.sensitivity import covariate_balance
        f, g, r = laws.simulate(laws.law("LB0"), 2000, seed(kind, i))
        f["cluster"] = np.arange(len(f)) // 10
        rng = np.random.default_rng(seed(kind, i) % 2**32)
        f["W"] = f["W"] + rng.normal(size=200)[f["cluster"].to_numpy()]
        fit = ltmle(f, g, r, ident="cluster")
        t = covariate_balance(fit)
        return kind, {"any": bool(t.findings), "reference": t.reference, "family": int(t.family_size)}

if __name__ == "__main__":
    counts = dict(a.split("=") for a in sys.argv[2:])
    jobs = [(k, i) for k, c in counts.items() for i in range(int(c))]
    out = {}
    with ProcessPoolExecutor(4) as ex:
        for k, v in ex.map(one, jobs):
            out.setdefault(k, []).append(v)
    json.dump(out, open(sys.argv[1], "w"), default=str)

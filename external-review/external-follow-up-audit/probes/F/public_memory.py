"""Fixed public budget comparisons at the audit pin. No studies or fit overrides."""
import json
import traceback
import warnings
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import TMLE
from cleverly.longitudinal import LTMLE, LongitudinalData
from cleverly.survival import ContinuousSurvivalTMLE, _chunked

SEED, N, TOL = 6431, 1200, 1e-10
CAUSES = {1: "first", 2: "other"}
ARMS = {"control": 0, "treated": 1}


def log(**fields):
    print(json.dumps(fields, default=str, allow_nan=False), flush=True)


def records():
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1, 1, N)
    p = .5 + .2*x
    a = rng.binomial(1, p)
    y = rng.binomial(1, .32 + .2*a + .22*x*(2*a-1))
    t = rng.exponential(np.exp(.45 + .3*a - .4*x + .5*a*x))
    c = rng.exponential(6., N)
    event = 1 + rng.binomial(1, .35 + .13*x)
    return pd.DataFrame(dict(x=x, a=a, y=y, p=p, q=1-p, t=t, c=c, event=event))


def fit(kind, budget):
    f = records()
    opts = dict(random_state=SEED, n_folds=2, simultaneous=False,
                max_memory_bytes=budget, n_jobs=1)
    if kind == "continuous":
        f["event"] *= (f.t <= f.c) & (f.t <= 3)
        f["t"] = np.minimum(np.minimum(f.t, f.c), 3.)
        return ContinuousSurvivalTMLE(
            [.65, 1.4], causes=CAUSES, learner_folds=2, step_size=.3,
            tol=.001, max_iter=50, **opts
        ).fit(f, time="t", event="event", treatment="a", baseline=["x"])
    glm = LogisticRegression(max_iter=500)
    if kind == "point":
        return TMLE(outcome_learner=glm, treatment_learner=LogisticRegression(max_iter=500),
                    estimands=("ey0", "ey1", "ate", "rr"), **opts).fit(
            f, outcome="y", treatment="a", covariates=["x"]).single()
    f["event"] *= (f.t <= 3)
    f["t"] = np.minimum(np.ceil(f.t), 3.)
    panel = LongitudinalData.from_time_to_event(
        f, time="t", event="event", treatment="a", baseline=["x"], grid=[1., 2., 3.],
        causes=CAUSES, treatment_probabilities={0: "q", 1: "p"}, mechanism_law="target")
    return LTMLE(ARMS, reference="control", horizons=[3], survival_model="iterated_mean",
                 outcome_learner=glm, pseudo_learner=LinearRegression(), **opts).fit(panel)


def error(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if x.shape != y.shape or not x.size or not (np.isfinite(x).all() and np.isfinite(y).all()):
        raise ValueError(f"empty, incompatible or nonfinite {x.shape} vs {y.shape}")
    return float(np.max(np.abs(x-y)))


def discrete_checks(out, nums):
    f = records()
    metrics = []
    for key, r in out.fits.items():
        a = ARMS[r.regimen.label]
        p = np.asarray(f.p if a else f.q)
        cause = {label: k for k, label in CAUSES.items()}[r.cause]
        q = r.steps[0].targeted
        d = q-q.mean()
        h_err = pseudo_err = repeated = competitor = 0.
        for i, step in enumerate(r.steps):
            t = i+1
            alive = np.asarray(f.t > i)
            h = (alive & (f.a.to_numpy() == a))/p
            future = r.steps[t].targeted if t < 3 else np.zeros(N)
            mine = np.asarray((f.t <= t) & (f.event == cause))
            z = mine + np.asarray(f.t > t)*future
            h_err = max(h_err, error(h, step.clever))
            pseudo_err = max(pseudo_err, error(z[alive], step.pseudo_outcome[alive]))
            repeated = max(repeated, error(h, h/p**i))
            competitor = max(competitor, error(z[alive], (mine + (~mine)*future)[alive]))
            d += h*(z-step.targeted)
            base = f"{key}/{t}"
            for field in ("initial", "targeted", "clever"):
                nums[base+"/"+field] = getattr(step, field)
            nums[base+"/scores"] = [np.average(step.pseudo_outcome-v, weights=step.clever)
                                     for v in (step.initial, step.targeted)]
        errs = [h_err, pseudo_err, error(q.mean(), r.psi_scaled), error(d, r.influence_curve_scaled)]
        log(regimen=key, errors_H_response_mean_EIF=errs, repeat_g=repeated,
            carry_past_competitor=competitor)
        metrics.append(max(errs) <= TOL and min(repeated, competitor) > TOL)
    return len(metrics) == 4 and all(metrics)


def collect(kind, budget):
    walks = []
    original = _chunked.run_walk

    def observe(plan, **kwargs):
        run = original(plan, **kwargs)
        walks.append((len(plan.bounds), int(kwargs["resident"]), int(run.replayed)))
        return run

    with warnings.catch_warnings(record=True) as seen, patch.object(_chunked, "run_walk", observe):
        warnings.simplefilter("always")
        out = fit(kind, budget)
    notices = [(w.category.__name__, str(w.message)) for w in seen]
    nums, statuses = {}, {}
    log(kind=kind, budget=budget, walks=walks, warnings=notices)
    for name, e in out.estimates.items():
        statuses[name] = (e.inference, e.support.label)
        nums[name+"/summary"] = [e.psi, e.variance, e.std_error, *e.ci, e.pvalue]
        nums[name+"/EIF"] = e.influence_curve
        log(parameter=name, status=statuses[name], summary=nums[name+"/summary"])
    valid = bool(statuses)
    if kind == "continuous":
        fold = np.asarray(out.estimator._outer_folds)
        rec = out.record
        nums["score"] = rec.standardized_score
        nums["initial"] = rec.initial_psi
        nums["cutoff"] = rec.cutoff
        statuses["walk"] = (rec.converged, rec.steps, rec.halvings)
        log(walk=statuses["walk"], score=nums["score"], cutoff=rec.cutoff)
        blocks, held, replay = walks[0]
        valid &= (len(walks) == 1 and rec.steps >= 2 and blocks > 1 and
                  ((held == blocks and replay == 0) if budget is None
                   else (held < blocks and replay > 0)))
    else:
        fold = np.full(N, -1)
        for index, (train, test) in enumerate(out.repeats[0].folds):
            assert np.array_equal(np.sort(train), np.setdiff1d(np.arange(N), test))
            assert np.all(fold[test] == -1)
            fold[test] = index
        valid &= np.all(fold >= 0)
        if kind == "point":
            fl = out.fluctuations["mean"]
            nums["initial"], nums["score"] = fl.score_initial, fl.score
            statuses["solve"] = (fl.converged, fl.n_iter)
            valid &= np.max(np.abs(fl.score_initial-fl.score)) > TOL
        else:
            valid &= discrete_checks(out, nums)
    sizes = np.unique(fold, return_counts=True)[1].tolist()
    log(fold_sizes=sizes, statuses=statuses, exercised=bool(valid))
    return nums, statuses, notices, fold, bool(valid and fold.size == N and len(sizes) == 2)


def check(kind, refusal):
    try:
        fit(kind, 1)
    except Exception as exc:
        log(kind=kind, refusal=type(exc).__name__, detail=str(exc))
        if type(exc).__name__ != refusal or exc.budget != 1 or not 1 < exc.predicted < 2**30:
            raise
        limit = int(exc.predicted)
    else:
        raise AssertionError("one-byte fit admitted")
    left, sl, wl, fl, ok1 = collect(kind, None)
    right, sr, wr, fr, ok2 = collect(kind, limit)
    assert list(left) == list(right)
    diffs, missed = {}, []
    for key, x in left.items():
        diffs[key] = error(x, right[key])
        altered = np.array(x, dtype=float, copy=True)
        altered.flat[-1] += .01
        if error(x, altered) <= TOL:
            missed.append(key)
    checks = dict(controls=not missed, numeric=max(diffs.values()) <= TOL, statuses=sl == sr,
                  warnings=wl == wr, folds=np.array_equal(fl, fr), paths=ok1 and ok2,
                  planted_status=sl != {**sl, next(iter(sl)): ("bad", "bad")},
                  planted_warning=wl != wl+[("UserWarning", "fake")],
                  planted_fold=not np.array_equal(fl, np.roll(fl, 1)))
    log(kind=kind, max_abs=diffs, missed=missed, checks=checks)
    return all(checks.values())


if __name__ == "__main__":
    passed = []
    for k, cls in [("continuous", "ContinuousSurvivalMemoryError"),
                   ("point", "PointMemoryError"), ("discrete", "LongitudinalMemoryError")]:
        try:
            passed.append(check(k, cls))
        except Exception:
            traceback.print_exc()
            passed.append(False)
    log(passed=passed)
    raise SystemExit(int(not all(passed)))

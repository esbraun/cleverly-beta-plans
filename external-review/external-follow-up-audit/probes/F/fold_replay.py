"""Trace actual outer predictions in one fixed continuous-time budget pair."""
import json
import sys
import warnings
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.survival import ContinuousSurvivalTMLE, CoxHazard, _chunked

N, SEED, FIT = 1200, 85361, 85362
LAST = 1.4
ROLES = ("treatment", "first", "other", "censor")
MODELS = []
BUILDS = []
WALKS = []
ACTIVE = None


def emit(kind, **values):
    print(json.dumps(dict(kind=kind, **values), allow_nan=False,
                     default=lambda x: x.item()), flush=True)


def fixture():
    # public_memory.py continuous law, including its unused outcome draw.
    rng = np.random.default_rng(SEED)
    x = rng.uniform(-1, 1, N)
    a = rng.binomial(1, .5 + .2*x)
    rng.binomial(1, .32 + .2*a + .22*x*(2*a-1))
    t = rng.exponential(np.exp(.45 + .3*a - .4*x + .5*a*x))
    c = rng.exponential(6., N)
    d = (1 + rng.binomial(1, .35 + .13*x))*((t <= c) & (t <= 3))
    return pd.DataFrame(dict(x=x, a=a, t=np.minimum(np.minimum(t, c), 3.), event=d))


FRAME = fixture()
INDEX = {x: i for i, x in enumerate(FRAME.x)}
RESPONSES = {
    "treatment": FRAME.a.to_numpy(),
    "first": np.asarray((FRAME.event == 1) & (FRAME.t <= LAST)),
    "other": np.asarray((FRAME.event == 2) & (FRAME.t <= LAST)),
    "censor": np.asarray((FRAME.event == 0) & (FRAME.t < LAST)),
}


def units(X):
    # x is continuous and unchanged when the first (arm) column is overwritten.
    return tuple(INDEX[x] for x in X[:, -1])


def train(model, X, y, roles):
    ids = units(X)
    model.role, = [r for r in roles if np.array_equal(RESPONSES[r][list(ids)], y)]
    model.train_ids = ids
    model.calls = []
    model.positive = int(np.sum(y))
    MODELS.append(model)


def observe(model, X, arm, values):
    ids = units(X)
    assert ids and len(ids) == len(set(ids)) and np.isfinite(values).all()
    model.calls.append((arm, ids, ACTIVE, float(np.ptp(values))))


class Propensity(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        train(self, X, y, ("treatment",))
        return super().fit(X, y, sample_weight=sample_weight)

    def predict_proba(self, X):
        p = super().predict_proba(X)
        observe(self, X, None, p[:, 1])
        return p


class Hazard(CoxHazard):
    def fit(self, X, time, event, entry=None):
        train(self, X, event, ROLES[1:])
        return super().fit(X, time, event, entry=entry)

    def cumulative_hazard(self, X, times):
        h = super().cumulative_hazard(X, times)
        arm, = np.unique(X[:, 0])
        assert arm in (0, 1)
        observe(self, X, int(arm), h[:, -1])
        return h


def fit(limit):
    return ContinuousSurvivalTMLE(
        [.65, LAST], causes={1: "first", 2: "other"}, n_folds=2, learner_folds=2,
        treatment_learner=Propensity(max_iter=500, random_state=FIT),
        hazard_library=(Hazard(),), censoring_library=(Hazard(),), cross_fit=True,
        random_state=FIT, max_memory_bytes=limit, n_jobs=1, simultaneous=False,
        step_size=.3, tol=.001, max_iter=50,
    ).fit(FRAME.copy(), time="t", event="event", treatment="a", baseline=["x"])


def trace(limit):
    MODELS.clear()
    BUILDS.clear()
    WALKS.clear()
    walk, fresh = _chunked.run_walk, _chunked._Walker.fresh

    def counted(plan, **kwargs):
        run = walk(plan, **kwargs)
        WALKS.append((plan.bounds, int(kwargs["resident"]), int(run.replayed)))
        return run

    def tagged(walker, k):
        global ACTIVE
        assert ACTIVE is None
        ACTIVE = len(BUILDS)
        BUILDS.append((k, len(walker.accepted)))
        try:
            return fresh(walker, k)
        finally:
            ACTIVE = None

    with patch.object(_chunked, "run_walk", counted), patch.object(_chunked._Walker, "fresh", tagged):
        return fit(limit)


def inspect(path, limit):
    out = trace(limit)
    fold = np.asarray(out.estimator._outer_folds)
    assert fold.shape == (N,) and len(np.unique(fold)) == 2
    held = [set(np.flatnonzero(fold == f)) for f in np.unique(fold)]
    (bounds, resident, replayed), = WALKS
    dense = limit is None
    rebuilt = {i for i, (k, steps) in enumerate(BUILDS) if steps > 0 and k >= resident}
    expected_replay = set(range(bounds[resident][0], N)) if resident < len(bounds) else set()
    required = len(bounds) > 1 and out.record.steps >= 2 and len(MODELS) == 8
    exercised = required and (
        resident == len(bounds) and replayed == 0 and not rebuilt if dense else
        0 <= resident < len(bounds) and replayed > 0 and bool(rebuilt)
    )
    emit("path", path=path, limit=limit, models=len(MODELS), folds=list(map(len, held)),
         blocks=len(bounds), resident=resident, steps=out.record.steps,
         converged=out.record.converged, replayed=replayed, fresh=len(BUILDS),
         replay_builds=len(rebuilt), expected="all resident" if dense else "actual replay",
         exercised=exercised)
    # Identify each independent model by its response and dominant prediction fold.
    # A mixed fold still fails exact membership below.
    models = {}
    for m in MODELS:
        seen = {j for _, ids, _, _ in m.calls for j in ids}
        key = m.role, max(range(2), key=lambda f: len(seen & held[f]))
        assert key not in models
        models[key] = m
    checks = [exercised]
    for role in ROLES:
        for f in range(2):
            model = models[role, f]
            trained = set(model.train_ids)
            swapped = set(models[role, 1-f].train_ids)
            exact_fit = len(trained) == len(model.train_ids) and trained == held[1-f]
            for arm in ((None,) if role == "treatment" else (0, 1)):
                calls = [c for c in model.calls if c[0] == arm]
                seen = {j for _, ids, _, _ in calls for j in ids}
                replay = {j for _, ids, i, _ in calls if i in rebuilt for j in ids}
                target = held[f]
                replay_target = target & expected_replay if arm is not None else set()
                expected = {}
                if arm is not None:
                    for i, (k, _) in enumerate(BUILDS):
                        lo, hi = bounds[k]
                        block = tuple(j for j in range(lo, hi) if j in target)
                        if block:
                            expected[i] = block
                actual = [(i, ids) for _, ids, i, _ in calls if i is not None]
                blocks_ok = actual == list(expected.items())
                if arm is None:
                    blocks_ok &= len(calls) == 1 and calls[0][1] == tuple(sorted(target))
                variable = max((c[3] for c in calls), default=0.) > 1e-8
                overlap = len(seen & trained)
                control = len(seen & swapped)
                active = (dense or arm is None or len(replay_target) > 0)
                ok = (exact_fit and 0 < model.positive < len(trained) and variable
                      and active and blocks_ok and seen == target and replay == replay_target
                      and overlap == 0 and control == len(target) > 0
                      and len(replay & swapped) == len(replay_target))
                emit("role", path=path, role=role, fold=f, arm=arm, trained=len(trained),
                     positives=model.positive, exact_fit=exact_fit, variable=variable,
                     calls=len(calls), expected=len(target), observed=len(seen),
                     missing=len(target-seen), extra=len(seen-target), blocks_ok=blocks_ok,
                     expected_overlap=0, overlap=overlap, swap_overlap=control,
                     replay_expected=len(replay_target), replay_observed=len(replay),
                     replay_overlap=len(replay & trained), replay_swap=len(replay & swapped),
                     ok=ok)
                checks.append(ok)
    return fold, all(checks)


def main():
    assert Path(cleverly.__file__).resolve().is_relative_to(Path(sys.argv[1]).resolve()/"src")
    assert len(INDEX) == N
    emit("start", n=N, seed=SEED, fit_seed=FIT, distinct=len(INDEX))
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            fit(1)
        except Exception as exc:
            assert type(exc).__name__ == "ContinuousSurvivalMemoryError" and exc.budget == 1
            limit = int(exc.predicted)
            assert 1 < limit < 2**30 and not MODELS
            emit("guard", refused=type(exc).__name__, predicted=limit, fits=len(MODELS))
        else:
            raise AssertionError("one byte admitted")
        left, ok1 = inspect("resident", None)
        right, ok2 = inspect("limited", limit)
    same = np.array_equal(left, right)
    emit("end", folds_equal=same, resident=ok1, limited=ok2, ok=ok1 and ok2 and same,
         warnings=[(w.category.__name__, str(w.message)) for w in seen])


if __name__ == "__main__":
    main()

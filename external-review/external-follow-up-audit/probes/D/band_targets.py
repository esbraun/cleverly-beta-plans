"""T02.binary joint family changes on one new sample. No coverage measurement."""
from dataclasses import asdict
import json
from pathlib import Path
import sys
import warnings

root = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(root), str(root / "src")]

import numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly.estimators import TMLE
from tests.studies import default_bands as study

SEED, N = 78037, 1000
BASE = ("ate", "att", "atc", "ey1", "ey0", "rr", "or")
P4 = ("ey_obs", "par", "paf")


def emit(**fields):
    print(json.dumps(fields, allow_nan=False), flush=True)


def learner():
    return LogisticRegression(C=1e6, max_iter=2000, solver="lbfgs")


def folds(r):
    assignment = np.full(N, -1)
    for index, (train, test) in enumerate(r.repeats[0].folds):
        assert np.array_equal(np.sort(train), np.setdiff1d(np.arange(N), test))
        assert np.all(assignment[test] == -1)
        assignment[test] = index
    assert np.all(assignment >= 0)
    return assignment


def points(r):
    return np.array([[r[k].psi, r[k].std_error, *r[k].ci] for k in BASE], float)


def error(a, b):
    assert a.shape == b.shape
    return float(np.max(np.abs(a - b)))


def members(band, wanted):
    return set(band) == set(wanted)


def run(frame, case, anchor, *, added=(), low=False):
    wanted = BASE + added
    expected = ("experimental for draw count" if low else
                "experimental, withheld or explicitly qualified for extra members" if added else
                "supported default joint family")
    out = dict(event="fit", case=case, wanted=wanted, expected=expected,
               expected_draws=9999 if low else 10000)
    result = None
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        try:
            # Match the exact shipped study call for the positive anchor.
            if case == "default":
                result = study.fit_cleverly(frame.copy())
            else:
                kw = {"n_multiplier": 9999} if low else {"estimands": wanted}
                model = TMLE(outcome_learner=learner(), treatment_learner=learner(),
                             random_state=0, **kw)
                result = model.fit(frame.copy(), outcome="Y", treatment="A",
                                   covariates=[c for c in frame.columns if c.startswith("W")]).single()
            out["points"] = {
                name: dict(psi=float(e.psi), inference=e.inference, support=asdict(e.support))
                for name, e in result.estimates.items()
            }
            out["fit_warnings"] = [str(w.message) for w in result.fit_warnings]
            b = result.simultaneous
            out["band"] = None
            if b is not None:
                out["band"] = dict(support=asdict(b.support), draws=int(b.n_replicates),
                                   kind=b.kind, scale=b.band_scale, reference=b.reference,
                                   alpha=float(b.alpha), critical=float(b.critical_value),
                                   scales=b.scales, endpoints=b.bands,
                                   members_match=members(b.bands, wanted),
                                   dropped_member_detected=not members(set(b.bands) - {wanted[-1]}, wanted))
            out["short"] = str(result.summary())
            out["full"] = str(result.summary(detail="full"))
            f = folds(result)
            out["fold_sizes"] = np.bincount(f).tolist()
            if case != "default" and anchor is not None:
                base = folds(anchor)
                out.update(same_folds=bool(np.array_equal(base, f)),
                           shifted_fold_detected=not np.array_equal(base, (f + 1) % 10),
                           common_point_error=error(points(result), points(anchor)))
                if b is not None and anchor.simultaneous is not None:
                    old = anchor.simultaneous
                    out.update(critical_difference=float(b.critical_value - old.critical_value),
                               common_band_error=error(np.array([b.bands[k] for k in BASE]),
                                                       np.array([old.bands[k] for k in BASE])))
        except Exception as exc:
            out.update(error=type(exc).__name__, message=str(exc))
        out["warnings"] = [[w.category.__name__, str(w.message)] for w in seen]
    emit(**out)
    return result


def main():
    assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
    assert study.ESTIMANDS == BASE
    emit(event="start", sample=SEED, fit=0, n=N, base=BASE, extra=P4)
    frame, _ = study.draw_from_seed(study.SCENARIO, N, SEED)
    anchor = run(frame, "default", None)
    for target in P4:
        run(frame, "plus_" + target, anchor, added=(target,))
    run(frame, "plus_three", anchor, added=P4)
    run(frame, "draw_control", anchor, low=True)
    emit(event="end", requests=6)


if __name__ == "__main__":
    main()

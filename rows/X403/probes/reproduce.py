"""Seed 3 data, seed 0 folds, n=240. Run from workspace root."""
import warnings
from tests.unit.test_few_folds import _fit, TMLE, ESTIMATORS, MethodConfigurationError

if __name__ == "__main__":
    for kind in ESTIMATORS:
        for k in (2, 3, 4, 5, 10):
            try:
                solo = _fit(kind, n_folds=k)
            except MethodConfigurationError as exc:
                assert k < 5 and "one split" in str(exc)
                solo = None
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter("always")
                fit = _fit(kind, n_folds=k, repeats=3)
                name = next(iter(fit.estimates))
                es = [r.estimates[name] for r in fit.repeats]
                e = es[0]
                print(kind.__name__, k, name, fit.estimates[name].psi,
                      [v.psi for v in es], e.ci, e.pvalue, e.support,
                      sum(v.ci is not None for v in es),
                      [w.category.__name__ for w in ws])
                if kind is TMLE and k == 5:
                    assert e.support.row == "T05.binary" != solo.estimates[name].support.row
                    print("solo", solo.estimates[name].support.row, str(e))

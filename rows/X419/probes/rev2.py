"""Run with no arguments for probes, or with 'tests' for warning readers."""
import ast
import inspect
import sys
import textwrap
import warnings
from pathlib import Path

import numpy as np
from cleverly.estimators import TMLE
from cleverly.exceptions import PositivityWarning

T = sys.modules[TMLE.__module__]
prefix = "The fitted probability of arm "


def scan(self, data, draws):
    if self._axis == "ipsi":
        return []
    keep = np.asarray(data.weights) > 0
    if data.two_phase is not None:
        keep &= np.asarray(data.two_phase.phase_two, bool)
    hits = []
    for i, d in enumerate(draws, 1):
        if not d.fits_treatment or d.treatment_mechanism == "known" or d.riesz is not None:
            continue
        split = not d.folds.is_single and (self._updates_by_fold or self.cv_evaluation)
        blocks = [test for _, test in d.folds] if split else [np.arange(data.n)]
        for j, rows in enumerate(blocks, 1):
            b = rows[keep[rows]]
            for s in range(data.n_strata) if data.strata is not None else [None]:
                r = b if s is None else b[data.strata[b] == s]
                if not r.size:
                    continue
                for k, c in enumerate(d.propensity.arms):
                    if np.all(d.propensity.values[r, k] == 0):
                        hits.append((data.arm_label(c), r.size, i if len(draws)>1 else None,
                                     j if split else None, None if s is None else data.stratum_label(s)))
    return hits


def emit(self, data, draws):
    hits = scan(self, data, draws)
    if hits:
        T._warn(prefix + str(hits), PositivityWarning, stacklevel=3)


original = TMLE._fit_single
source = textwrap.dedent(inspect.getsource(original))
anchor = "    self._warn_on_estimated_weights(data)"
assert source.count(anchor) == 1
env = dict(vars(T), emit=emit)
exec("from __future__ import annotations\n" + source.replace(
    anchor, "    emit(self, data, nuisances)\n" + anchor), env)
TMLE._fit_single = env["_fit_single"]


def readers():
    import pytest
    paths = []
    for p in sorted(Path("tmle/tests/unit").glob("test_*.py")):
        code = p.read_text()
        if "PositivityWarning" not in code:
            continue
        tree = ast.parse(code)
        funcs = [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        names = {"PositivityWarning"}
        while True:
            before = len(names)
            for n in funcs:
                body = ast.unparse(n)
                if any(x in body for x in names):
                    names.add(n.name)
            if len(names) == before:
                break
        for n in tree.body:
            if isinstance(n, ast.ClassDef):
                paths.extend(f"{p}::{n.name}::{m.name}" for m in n.body
                             if isinstance(m, ast.FunctionDef) and m.name in names
                             and m.name.startswith("test_") and n.name.startswith("Test"))
            elif isinstance(n, ast.FunctionDef) and n.name.startswith("test_") and n.name in names:
                paths.append(f"{p}::{n.name}")
    print(len(paths), "test functions", flush=True)
    sys.exit(pytest.main(["-q", "-k", "not test_a_worker_shows_nothing_inside_a_muted_block", "-p", "no:cacheprovider", *paths]))


if __name__ == "__main__" and sys.argv[1:] == ["tests"]:
    readers()


if __name__ == "__main__":
    import pandas as pd
    from sklearn.dummy import DummyClassifier as D
    from sklearn.linear_model import LogisticRegression

    rng = np.random.default_rng([419170936, 84, 62, 5])
    n = 500
    x = rng.normal(size=n)
    a = rng.binomial(1, .2, n)
    y = rng.binomial(1, .5, n).astype(float)

    def run(target, flip=False, logistic=False, repeats=1):
        frame = pd.DataFrame(dict(X=x, A=1-a if flip else a, Y=y))
        results = []
        for method in (original, env["_fit_single"]):
            TMLE._fit_single = method
            with warnings.catch_warnings(record=True) as seen:
                warnings.simplefilter("always")
                f = TMLE(estimands=(target,), repeats=repeats, n_folds=5,
                         outcome_learner=D(), random_state=419170936,
                         treatment_learner=LogisticRegression() if logistic else
                         D(strategy="most_frequent")).fit(
                             frame, treatment="A", outcome="Y", covariates=["X"]).single()
            results.append((f[target].psi, f[target].ci))
        assert results[0] == results[1]
        hits = [str(w.message) for w in seen if prefix in str(w.message)]
        assert len(hits) == int(not logistic)
        print(target, flip, hits, results[1][0])
        return f

    for t in ("att", "atc", "ate"):
        for flip in (False, True):
            run(t, flip)
    run("ey0")
    run("att", logistic=True)
    f = run("att", repeats=3)
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        f.diagnostics.truncation_curve()
    print("extra", sum(prefix in str(w.message) for w in seen))
    assert not any(prefix in str(w.message) for w in seen)

    from types import SimpleNamespace as NS

    class Split(list):
        is_single = False

    r = np.arange(6)
    data = NS(n=6, weights=np.array([1, 1, 0, 1, 1, 1]), two_phase=None,
              strata=np.array([0, 0, 0, 0, 1, 1]), n_strata=2,
              arm_label=str, stratum_label=str)
    folds = Split([(r[3:], r[:3]), (r[:3], r[3:])])

    def draw(p):
        return NS(folds=folds, fits_treatment=True, treatment_mechanism="estimated",
                  riesz=None, propensity=NS(arms=(0, 1), values=np.column_stack([1-p, p])))

    draws = [draw(np.full(6, .5)), draw(np.array([0, 0, .7, .5, .5, .5]))]
    settings = NS(_axis="point", _updates_by_fold=True, cv_evaluation=False)
    print("split", scan(settings, data, draws))
    assert scan(settings, data, draws) == [("1", 2, 2, 1, "0")]
    settings._updates_by_fold = False
    assert scan(settings, data, draws) == []

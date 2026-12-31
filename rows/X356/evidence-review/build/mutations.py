"""One source substitution at a time in memory. Restore even on failure."""

from pathlib import Path
import inspect
import numpy as np
import pytest
import cleverly
import cleverly.effect_modification as em
from cleverly.estimators import reduced as red
from tests.unit import test_drtmle_projection_coding as test

print(Path(cleverly.__file__).parts[-4:])



def check(label, fn, old, new, run):
    source = inspect.getsource(fn)
    assert old in source
    namespace = {}
    exec(
        "from __future__ import annotations\n" + source.replace(old, new),
        fn.__globals__,
        namespace,
    )
    prior = fn.__code__
    try:
        fn.__code__ = namespace[fn.__name__].__code__
        try:
            run()
        except (AssertionError, np.linalg.LinAlgError) as error:
            print(type(error).__name__)
            print(label, "FAIL as required")
        else:
            raise RuntimeError(label + " survived")
    finally:
        fn.__code__ = prior
    run()
    print(label, "restored PASS")


def transform():
    test.test_transform(600, True)


def mapping():
    with pytest.MonkeyPatch.context() as mp:
        test.test_mapping(mp, True)


qr = em.orthonormal_terms
back = em.restore_terms
fit = red.fit_reduced
check("unweighted", qr, "weights / weights.mean()", "np.ones(n)", transform)
check("declared", qr, 'np.argsort(~constant, kind="stable")', "np.arange(p)", transform)
check("sign", qr, "factor *= np.sign(np.diag(factor))[:, None]", "pass", transform)
for k, s in [("hgb", 9), ("tree", 5)]:
    check(
        k,
        fit,
        "terms, transform = orthonormal_terms(terms, data.weights)",
        "transform = (np.eye(3), np.ones(3), np.arange(3))",
        lambda: test.test_witness(k, s),
    )
check(
    "T",
    back,
    "return restored * scales",
    "return values @ np.linalg.inv((factor * scales[order])[:,np.argsort(order)])",
    mapping,
)
check(
    "transpose",
    back,
    "return restored * scales",
    "return values @ (factor * scales[order])[:,np.argsort(order)].T",
    mapping,
)
check(
    "slabs",
    fit,
    "restore_terms(np.stack(term_slabs, -1), transform)",
    "np.stack(term_slabs, -1)",
    mapping,
)
check(
    "double",
    fit,
    "evaluated = _replace_families(base, fresh)",
    "evaluated = _replace_families(base, fresh)\n        if 'qr' not in fresh: evaluated=replace(evaluated,qr=restore_terms(base.qr,transform))",
    mapping,
)
check(
    "constant last, order ignored",
    back,
    "restored[..., order] = values @ factor",
    "restored = values @ factor",
    mapping,
)
check(
    "plain triangular solve",
    back,
    "return restored * scales",
    "from scipy.linalg import solve_triangular\n    T=np.linalg.inv((factor*scales[order])[:,np.argsort(order)])\n    return solve_triangular(T.T,values.reshape(-1,len(order)).T,lower=True).T.reshape(values.shape)",
    mapping,
)
check("mine: scales dropped", back, "return restored * scales", "return restored", mapping)
check("mine: gr2 on raw columns", fit, "term_weights: list[FloatArray | None] = (", "term_weights = [np.asarray(basis)[:, j] for j in range(terms.shape[1])] if name == 'gr2' else (", mapping)
check("mine: Q_r trained at the snapped index", fit, "fit_design=original", "fit_design=design", lambda: test.test_hand_computed("pooled", False))

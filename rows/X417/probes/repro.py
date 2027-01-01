"""Run from the parent of the two checkouts. Unit fixture seed 38500."""
import runpy
import warnings
from fractions import Fraction as F

import numpy as np
from cleverly._model_scope import _row_support

t = runpy.run_path("tmle/tests/unit/test_constant_level.py")


def inspect(z, design, names):
    a = np.stack([design(k, 1, z) for k in ("r", "never")], 1)
    k = names.index("first")
    g, l, u = _row_support(a, np.ones(len(z)), *(np.ones(a.shape[:2]),) * 2)
    msm = t["MSM"](design=design, terms=names, design_kind="known", link="identity")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")

        result = t["fit"](z, msm=msm)
        est = result.estimates["msm_regimen[first]"]
    print(len(np.unique(g)), l[:, :, k].sum(0), u[k], est.psi,
          est.ci if est.supplies_inference else None, est.inference, est.support.label,
          sorted(set(type(v.message).__name__ for v in w)))
    if __name__ == "__main__":
        print([str(v.message)[:450] for v in w])
    return result, est


if __name__ == "__main__":
    z = t["panel"]()
    z.loc[z.index >= 80, "W"] = 0
    d = 2e-10
    x = np.array([[1, 0, 0, 0], [1, d, 0, 0], [1, -d, 0, 0],
                  [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, .9994]])

    def design(label, time, h):
        v, w = h.V.to_numpy(int), h.W.to_numpy(int)
        return x[np.where(w, 3, v) if label == "r" else np.where(w, 4+v, 2)]

    # First column of X inverse-Gram up to the common determinant.
    a = np.vstack([design(k, 1, z) for k in ("r", "never")])
    pairs = [(F(b), F(c)) for b, c in a[:, :2]]
    s = sum(c*c for b, c in pairs)
    q = sum(b*c for b, c in pairs)
    ratio = abs(q) / max(abs(b*s-c*q) for b, c in pairs)
    print(float(ratio), ratio > F(1e-9))
    result, est = inspect(z, design, ("first", "second", "third", "fourth"))
    assert ratio > F(1e-9) and est.supplies_inference

    from unittest.mock import patch

    names = ("first", "second", "third", "fourth")

    def controlled(a, *args):
        g, l, u = _row_support(a, *args)
        l[a[:, :, 1] == 1, 0] = True
        if mode != "gap":
            g[a[:, :, 0] != 0] = 10
            g[a[:, :, 1] == 1] = 10 if mode == "joined" else 11
        return g, l, u

    for mode in ("gap", "split", "joined"):
        if mode != "gap":
            z.loc[z.W == 1, "Y"] = 5.
            x[1:3, 0] = 1-1e-10
            x[1:3, 1] = [7.5e-10, -7.5e-10]
            x[5, 3] = -1.

            def design(label, time, h):
                v, w = h.V.to_numpy(int), h.W.to_numpy(int)
                return x[np.where(w, 4+v, v) if label == "r" else np.where(w, 3, 2)]

        msm = t["MSM"](design=design, terms=names, design_kind="known", link="identity")
        with warnings.catch_warnings(), patch("cleverly._model_scope._row_support", controlled):
            warnings.simplefilter("ignore")
            e = t["fit"](z, msm=msm).estimates["msm_regimen[first]"]
        print(mode, e.psi, e.inference, e.ci if e.supplies_inference else None)
        assert e.supplies_inference == (mode == "joined")

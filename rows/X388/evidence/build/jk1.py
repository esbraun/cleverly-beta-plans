"""Map JK1 column changes to each solve's own Gram. Run on base then tmle."""

from pathlib import Path
import json
import numpy as np
from cleverly import msm
from tests.unit import test_projection_fold_rank as t, test_replicate_projection_fits as rep

v = 315 + np.random.default_rng(388).normal(size=400)
frame, design = rep.design(rep.units().assign(V=v), "JK1")


def fit():
    return rep.point(
        frame, design, **t.msm(additive=True), estimands=["msm"], replicate_variance="refit"
    )


x = fit()
e = rep.named(x, "V")
values = e.replicate.covariance.values
print(e.replicate.covariance.names, e.psi, e.ci)
phi = x.nuisance.msm.design
h = x.nuisance.msm.weights


def gram(w):
    return np.einsum("ijp,ijq,ij,i->pq", phi, phi, h, w) / float(w.sum())


g = [gram(x.data.with_replicate_weights(i).weights) for i in range(40)]
r = np.array([1 / np.linalg.cond(matrix) for matrix in g])
failed = np.flatnonzero(r < 1e-10)
print(
    "parent rcond", 1 / np.linalg.cond(gram(x.data.weights)), "weighted failures", failed.tolist()
)
print("reciprocals", r[failed])
root = Path(__file__).parent
tree = Path.cwd().name
(root / f"{tree}-jk1.json").write_text(
    json.dumps([values.tolist(), e.ci, r.tolist()]) + "\n", newline="\n"
)
if tree == "tmle":
    old, ci, r0 = json.loads((root / "base-jk1.json").read_text())
    np.testing.assert_array_equal(r, r0)
    old = np.array(old)
    same = np.array([a.tobytes() == b.tobytes() for a, b in zip(values, old, strict=True)])
    print("unequal indices", np.flatnonzero(~same).tolist())
    assert same[r >= 1e-10].all()
    diff = values - old
    diff[:, 0] += 315 * diff[:, 2]
    print("max mapped change", abs(diff).max(axis=0), "endpoint moves", np.array(e.ci) - ci)
    import pytest

    touched = []
    original = msm._refine_projection

    def trace(matrix, beta, residual):
        if msm._raw_rank(matrix):
            original(matrix, beta, residual)
        else:
            touched.append(matrix.copy())

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(msm, "_refine_projection", trace)
        raw = rep.named(fit(), "V")
    assert raw.replicate.covariance.values.tobytes() == old.tobytes()
    assert list(raw.ci) == ci
    assert all(any(np.array_equal(matrix, g[j]) for j in failed) for matrix in touched)
    print(len(touched), "refinements suppressed for control, BASE values and endpoints restored")

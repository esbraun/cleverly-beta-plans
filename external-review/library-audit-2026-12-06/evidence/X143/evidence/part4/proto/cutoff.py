"""The eigenvalue cutoff (1e-13) of main's curvature loop against the exact trace.

Rescaling one covariate by s, with its coefficient divided by s, is the same model; with no
penalty the bias of nu^2 is invariant to it (the root nu is the same function of the data, and the
Rilstone-Srivastava-Ullah expansion is covariant under a linear reparametrization). Main keeps
only sandwich eigenvalues above 1e-13 of the largest, so once the coefficient variances span more
than 13 orders of magnitude it drops curvature. The block form takes the exact trace.
"""
import numpy as np
from blockstack import BlockStack
from cleverly.sensitivity._second_order import PluginStack, StackFold

rng = np.random.default_rng(5)
n, folds = 240, 3
z = rng.normal(size=(n, 2))
theta0 = np.array([[0.2, 0.5, -0.4]])
x0 = np.column_stack([np.ones(n), z])
g = 1 / (1 + np.exp(-(x0 @ theta0[0])))
arms = (rng.random(n) < g).astype(int)
w = rng.uniform(0.5, 2.0, n)
w = w / w.mean()
labels = np.arange(n) % folds


def stacks(s: float, group: str):
    x = x0.copy()
    x[:, 2] *= s
    theta = theta0.copy()
    theta[0, 2] /= s
    fl = [StackFold(x, theta + 0.0 * f, np.zeros((3, 3)), labels != f, labels == f) for f in range(folds)]
    cond = 1 if group == "att" else None
    args = (fl, arms, 2, w, group, 1, 0, cond)
    return PluginStack(*args), BlockStack(*args, block=50)


print(f"{'group':5s} {'s':>8s} {'main point':>22s} {'block point':>22s}  main/block-1")
for group in ("mean", "att"):
    for s in (1.0, 1e2, 1e4, 1e5, 1e6, 1e7, 1e8):
        old, new = stacks(s, group)
        a = old.bias().point
        b = new.bias()[0]
        kept = len(old._eigen(old.root_variance()))
        print(f"{group:5s} {s:8.0e} {a:22.15e} {b:22.15e}  {a / b - 1:+.2e}  eigen kept {kept}/{old.layout.size}")

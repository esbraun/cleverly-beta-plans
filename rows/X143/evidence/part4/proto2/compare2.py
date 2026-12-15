"""Rev-2 engine (blockstack2.BlockStack2) against main's PluginStack on the unit test's stacks.

As proto/compare.py, plus a fold whose null direction is training-only (a covariate that is zero
on fold 0's training rows and not on its test rows), so rho_0 has a component on the null
direction (plan section 2.1, review m5).
"""
import sys
import numpy as np
import os
if os.environ.get('ENGINE') == '3':
    from blockstack3 import BlockStack3 as BlockStack2
else:
    from blockstack2 import BlockStack2
import tests.unit.test_omitted_variable_plugin_second_order as t
from cleverly.sensitivity._second_order import PluginStack, StackFold

rows_out = []


def rebuild(stack, cls=BlockStack2, **kw):
    return cls(stack.folds, stack.index, stack.k, stack.weights, stack.group, stack.arm,
               stack.versus, stack.conditioning, known=stack.known,
               mass=None if stack.cluster is not None else stack.mass,
               cluster=stack.cluster, strata=stack.strata, **kw)


def compare(name, stack, block=7, quiet=False):
    ref = stack.bias()
    new = rebuild(stack, block=block)
    point, curve, root = new.bias()
    dev_point = abs(point - ref.point) / abs(ref.point)
    dev_root = float(np.max(np.abs(root - ref.root)) / np.max(np.abs(ref.root)))
    scale = max(float(np.max(np.abs(ref.curve))), float(np.max(np.abs(stack.rows(stack.root)))))
    dev_curve = float(np.max(np.abs(curve - ref.curve)) / scale)
    if stack.folds:
        var = stack.root_variance()
        dv = max(float(np.max(np.abs(new.Vkk[k] - var[stack.layout.theta(k), stack.layout.theta(k)]))
                       / np.max(np.abs(var[stack.layout.theta(k), stack.layout.theta(k)])))
                 for k in range(len(stack.folds)))
    else:
        dv = 0.0
    rows_out.append((name, dev_point, dev_root, dev_curve, dv))
    if not quiet:
        print(f"{name:34s} point {dev_point:.2e}  root {dev_root:.2e}  curve {dev_curve:.2e}  Vkk {dv:.2e}",
              flush=True)


def null_stacks():
    """Two null-direction families: a duplicated column (null in every fold, orthogonal to every
    row) and a training-only null (fold 0: a covariate zero on its training rows)."""
    rng = np.random.default_rng(11)
    n = 60
    x = np.column_stack([np.ones(n), rng.normal(size=(n, 2))])
    labels = np.arange(n) % 3
    arms = (rng.random(n) < 0.5).astype(int)
    out = {}
    for kind in ("duplicate", "train-only"):
        if kind == "duplicate":
            xx = np.column_stack([x, x[:, 2]])
        else:
            extra = rng.normal(size=n) * (labels == 0)
            xx = np.column_stack([x, extra])
        theta = np.array([[0.2, 0.3, -0.1, -0.1]])
        folds = []
        for f in range(3):
            train, test = labels != f, labels == f
            th = theta + 0.02 * f
            p = 1 / (1 + np.exp(-(xx @ th[0])))
            info = (xx[train] * (p * (1 - p))[train][:, None]).T @ xx[train]
            vals, vecs = np.linalg.eigh(info)
            nul = vecs[:, :1] if vals[0] < 1e-10 * vals[-1] else np.zeros((4, 0))
            folds.append(StackFold(xx, th, np.zeros((4, 4)), train, test, null=nul))
        w = rng.uniform(0.5, 2, n)
        out[f"null {kind} ATE"] = PluginStack(folds, arms, 2, w, "mean", 1, 0, None)
        out[f"null {kind} ATT"] = PluginStack(folds, arms, 2, w, "att", 1, 0, 1)
    return out


if __name__ == "__main__":
    for case in t.W10_CASES:
        for cluster in (False, True):
            for block in (1, 7):
                compare(f"W10 {t._w10_id(case)}{' cl' if cluster else ''} b{block}",
                        t._random_stack(*case, cluster=cluster), block=block, quiet=block == 1)
    for name, (design, _, _) in t.W12.items():
        compare(f"{name}", design.stack(t.LAW_ROWS), block=3)
        if not design.known:
            compare(f"{name} off-law", design.stack(1000, theta=design.theta() + 0.1), block=5)
    compare("known-ate", t.Design(known=True).stack(t.LAW_ROWS), block=3)
    compare("W11 cox-snell m=400", t.BASE.stack(400), block=3)
    compare("W11 random design", t.random_design_stack(10**7), block=2)
    for name, stack in null_stacks().items():
        compare(name, stack, block=7)
    worst = max(max(r[1:]) for r in rows_out)
    print(f"cases {len(rows_out)}  worst relative deviation {worst:.2e}")

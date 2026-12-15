"""Compare the block prototype with main's PluginStack on the unit test's stacks.

PYTHONPATH=<p3base>/src:<p3base>:<proto>. Prints, per case, the relative deviation of the
point bias, the full root bias (max over coordinates, relative to max |root|), the curve (relative to the larger of max |curve| and max |row entry|: the random design
curve is zero at the law, so its own scale is rounding noise), and the
diagonal fold blocks of the root variance.
"""
import sys
import numpy as np
from blockstack import BlockStack
import tests.unit.test_omitted_variable_plugin_second_order as t
from cleverly.sensitivity._second_order import PluginStack, StackFold

rows_out = []


def rebuild(stack: PluginStack, cls=BlockStack, **kw):
    return cls(stack.folds, stack.index, stack.k, stack.weights, stack.group, stack.arm,
               stack.versus, stack.conditioning, known=stack.known,
               mass=None if stack.cluster is not None else stack.mass,
               cluster=stack.cluster, strata=stack.strata, **kw)


def compare(name, stack: PluginStack, block=7):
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
    print(f"{name:34s} point {dev_point:.2e}  root {dev_root:.2e}  curve {dev_curve:.2e}  Vkk {dv:.2e}",
          flush=True)


# W10's random stacks: K 2/3, ey/ate/att/atc, 1 or 3 folds, with and without clusters.
for case in t.W10_CASES:
    for cluster in (False, True):
        compare(f"W10 {t._w10_id(case)}{' cl' if cluster else ''}",
                t._random_stack(*case, cluster=cluster))

# W12's fixed designs, at the law (mass and strata), at the witness's LAW_ROWS.
for name, (design, _, _) in t.W12.items():
    compare(f"{name}", design.stack(t.LAW_ROWS), block=3)
compare("known-ate", t.Design(known=True).stack(t.LAW_ROWS), block=3)
compare("W11 cox-snell m=400", t.BASE.stack(400), block=3)
compare("W11 random design", t.random_design_stack(10**7), block=2)

# A duplicated column: a null direction in every fold.
rng = np.random.default_rng(11)
n = 60
x = np.column_stack([np.ones(n), rng.normal(size=(n, 2))])
x = np.column_stack([x, x[:, 2]])
theta = np.array([[0.2, 0.3, -0.1, -0.1]])
labels = np.arange(n) % 3
arms = (rng.random(n) < 0.5).astype(int)
folds = []
for f in range(3):
    train, test = labels != f, labels == f
    info = sum(((np.exp(x[i] @ theta[0]) / (1 + np.exp(x[i] @ theta[0])) ** 2) * np.outer(x[i], x[i]))
               for i in np.flatnonzero(train))
    vals, vecs = np.linalg.eigh(info)
    folds.append(StackFold(x, theta + 0.02 * f, np.zeros((4, 4)), train, test, null=vecs[:, :1]))
compare("null-direction 3 folds", PluginStack(folds, arms, 2, rng.uniform(0.5, 2, n), "mean", 1, 0, None))
compare("null-direction ATT", PluginStack(folds, arms, 2, rng.uniform(0.5, 2, n), "att", 1, 0, 1))

worst = max(max(r[1:]) for r in rows_out)
print(f"cases {len(rows_out)}  worst relative deviation {worst:.2e}")

import numpy as np, warnings
from cleverly.fluctuation._score import *
from cleverly.fluctuation._score import finite_root, certified_root
from cleverly.msm import check_projection_rank
from cleverly.estimators._outcome_floor import design_levels
from cleverly.utils.bounds import resolve_outcome_floor


def acc(x, w):
    try:
        check_projection_rank((x * w[:, None]).T @ x / w.sum(), ["a", "b"])
        return "accepted"
    except Exception as e:
        return "refused " + str(e)[60:150]


n = 1000
x = np.ones((n, 2))
x[-1, 1] += 1e-12
y = np.full(n, 0.5)
y[-1] = 0
q = np.full(n, 0.45)
q[-1] = 1e-7
w = np.ones(n)
print("F1", certified_root(x, y, w, q), finite_root(x, y, w, q), acc(x, w))
for d in (1e-3, 1e-4, 1e-5, 1e-6):
    x[-1, 1] = 1 + d
    print("  gap", d, finite_root(x, y, w, q), acc(x, w))
x = np.array([[1, 1], [1, 1 + 1e-8], [1, 2]])
y = np.array([0.5, 0.5, 0])
w = np.array([1, 1, 1e-16])
q = np.array([0.45, 0.45, 1e-7])
print(
    "F2",
    finite_root(x, y, w, q),
    "weighted:",
    acc(x, w),
    "| unweighted:",
    acc(x, np.ones(3)),
)
for d, ww in ((1e-8, 1), (1e-6, 1), (1e-5, 1), (1e-4, 1), (1e-6, 1e-4), (1e-5, 1e-4)):
    X = np.array([[1, 1], [1, 1 + d], [1, 2]])
    W = np.array([1, 1, ww])
    print("  gap", d, "w", ww, finite_root(X, y, W, q), acc(X, W))
x = np.array([[1, 0], [1, 1e-8], [1, 1.0]])
print("F5", separated_rows(x, np.array([0.5, 0, 0]), np.ones(3)), acc(x, np.ones(3)))
for d in (1e-5, 1e-6, 1e-7):
    print(
        "  ",
        d,
        separated_rows(
            np.array([[1, 0], [1, d], [1, 1.0]]), np.array([0.5, 0, 0]), np.ones(3)
        ),
    )
g = np.repeat(np.arange(3), 100)
y = np.where(g == 2, 0.5, 1e-4)
for o in (0, 2):
    X = np.column_stack([np.ones(300), *(g == k for k in range(3) if k != o)]).astype(
        float
    )
    print(
        "F6 out",
        o,
        resolve_outcome_floor(
            "auto", y, 0 * y, np.ones(300), groups=design_levels(X)
        ).lower,
    )

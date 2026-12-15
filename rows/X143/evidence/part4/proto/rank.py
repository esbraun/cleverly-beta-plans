"""_stacks' rank decision: main's matrix_rank(sqrt(w) X_train) against two streamed replacements.

* tsqr: R of a row-blocked Householder QR (R_{j+1} = qr([R_j; block_j], mode="r")), then the
  singular values of R with main's own tolerance, s_max * max(n_train, d) * eps.
* gram: the rank of X'WX accumulated in row blocks, numpy's default tolerance on its eigenvalues.

The designs: a random design, an exact duplicate column, a full one-hot block beside the
intercept, and near-collinear columns at a range of relative singular values.
"""
import numpy as np

rng = np.random.default_rng(3)
n, d, block = 6000, 40, 1024
eps = np.finfo(float).eps


def tsqr_rank(a: np.ndarray) -> tuple[int, float]:
    r = np.zeros((0, a.shape[1]))
    for lo in range(0, a.shape[0], block):
        r = np.linalg.qr(np.vstack([r, a[lo:lo + block]]), mode="r")
    s = np.linalg.svd(r, compute_uv=False)
    tol = s.max() * max(a.shape) * eps
    return int((s > tol).sum()), float(s.min() / s.max())


def gram_rank(a: np.ndarray) -> int:
    g = np.zeros((a.shape[1], a.shape[1]))
    for lo in range(0, a.shape[0], block):
        b = a[lo:lo + block]
        g += b.T @ b
    return int(np.linalg.matrix_rank(g, hermitian=True))


def design(kind: str, delta: float = 0.0) -> np.ndarray:
    x = np.column_stack([np.ones(n), rng.normal(size=(n, d - 1))])
    if kind == "duplicate":
        x[:, -1] = x[:, 1]
    elif kind == "onehot":
        levels = rng.integers(0, 4, n)
        x[:, -4:] = np.eye(4)[levels]  # sums to the intercept: an exact null direction
    elif kind == "near":
        x[:, -1] = x[:, 1] + delta * rng.normal(size=n)
    return x


w = rng.uniform(0.2, 3.0, n)
print(f"{'design':18s} {'smin/smax':>10s} {'main':>5s} {'tsqr':>5s} {'gram':>5s}")
cases = [("random", 0.0), ("duplicate", 0.0), ("onehot", 0.0)] + [
    ("near", 10.0 ** -e) for e in (2, 4, 6, 7, 8, 9, 10, 11, 12, 13, 14)
]
agree_tsqr = agree_gram = 0
for kind, delta in cases:
    a = design(kind, delta) * np.sqrt(w)[:, None]
    main = int(np.linalg.matrix_rank(a))
    ts, rel = tsqr_rank(a)
    gr = gram_rank(a)
    agree_tsqr += ts == main
    agree_gram += gr == main
    label = kind if kind != "near" else f"near 1e{int(np.log10(delta))}"
    print(f"{label:18s} {rel:10.1e} {main:5d} {ts:5d} {gr:5d}")
print(f"tsqr agrees in {agree_tsqr}/{len(cases)}, gram in {agree_gram}/{len(cases)}")

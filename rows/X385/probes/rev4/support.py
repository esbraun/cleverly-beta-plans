"""Exact decisions on the evaluated projection. No fit or variance changes."""
from fractions import Fraction as F
from math import lcm
import numpy as np
from cleverly.msm import link_for


def integers(values):
    pairs = [float(x).as_integer_ratio() for x in values]
    scale = max(b for a, b in pairs)
    return [a * (scale // b) for a, b in pairs]


def independent(X):
    basis, pivots = [], {}
    for x in X:
        v = list(map(F, x))
        for j, row in pivots.items():
            if v[j]:
                v = [a-v[j]*b for a, b in zip(v, row)]
        j = next((i for i, a in enumerate(v) if a), None)
        if j is not None:
            pivots[j] = [a/v[j] for a in v]
            basis.append(x)
            if len(basis) == len(x):
                return basis
    raise ArithmeticError("no basis")


def inverse(A):
    """Return a nonzero common integer multiple of the inverse."""
    p = len(A)
    M = [list(map(F, row))+[F(i == j) for j in range(p)] for i, row in enumerate(A)]
    for j in range(p):
        h = next((i for i in range(j,p) if M[i][j]), None)
        if h is None:
            raise ArithmeticError("singular equation")
        M[h], M[j] = M[j], M[h]
        M[j] = [a/M[j][j] for a in M[j]]
        for i in range(p):
            if i != j and M[i][j]:
                M[i] = [a-M[i][j]*b for a,b in zip(M[i],M[j])]
    d = lcm(*(x.denominator for row in M for x in row[p:]))
    return np.array([[int(x*d) for x in row[p:]] for row in M], dtype=object)


def masks(X, w, h, slope):
    n, c, p = X.shape
    live = (w[:, None] > 0) & (h > 0) & np.any(X != 0, axis=2)
    if not np.all(np.isfinite(slope[live])) or np.any(slope[live] <= 0):
        raise ArithmeticError("indeterminate curvature")
    A = np.array([integers(col) for col in X[live].T], dtype=object).T
    B = inverse(independent(A))
    C = A @ B
    label = np.arange(p)
    for row in C:
        ix = label[row != 0]
        if np.any(ix != ix[0]):
            label[np.isin(label, ix)] = ix[0]
    group = np.full((n,c), -1)
    group[live] = label[np.argmax(C != 0, axis=1)]
    read = {b: np.any(B[:,label == b] != 0, axis=1) for b in set(label)}
    on = np.zeros((n,c,p), bool)
    if len(read) == p:
        # All components have one basis direction, including saturated designs.
        on[live] = (C @ B.T) != 0
    else:
        d = np.array(integers(np.broadcast_to(w[:,None],h.shape)[live]),dtype=object)
        d *= np.array(integers(h[live]),dtype=object)
        d *= np.array(integers(slope[live]),dtype=object)
        J = A.T @ (A*d[:,None])
        on[live] = (A @ inverse(J)) != 0
    return group, read, on


def projection(data, m):
    x = np.asarray(m.model.design)
    fn = link_for(m.model.link)
    eta = np.einsum("ijp,p->ij", x, m.projection.beta)
    slope = np.broadcast_to(fn.slope(fn.inverse(eta)), x.shape[:2])
    return masks(x, np.asarray(data.weights), m.model.weights, slope)


def checks(parts, j):
    group, read, on = parts
    yield on[:,:,j]
    for b, use in read.items():
        if use[j]:
            yield (group == b) & on[:,:,j]

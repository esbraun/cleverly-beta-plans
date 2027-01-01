from fractions import Fraction as Q
import numpy as np
from cleverly import effect_curves as ec


def certify(axes, target, scale, on, risk):
    p = target.pooled
    b = np.vstack((p.numerators_t[on], p.numerators_r[on]))
    rank = b.shape[1]
    x, y = [a.raw[on] for a in axes]
    if scale == "difference":
        t = ec._difference_columns([a.z[on] for a in axes])
        c = np.vstack((t, -t))
    else:
        c = np.vstack([v[on] for v in ec._log_ratio_numerators(axes, target.betas)])
    c = np.column_stack((c, np.concatenate([v[on] for v in risk])))
    left = c - b @ np.linalg.solve(b.T @ b, b.T @ c)
    if not np.all(np.max(abs(left), axis=0) <= 1e-10 * np.max(abs(c), axis=0)):
        return False
    # Recover affine coordinates exactly before the fitted normalizations round.
    i, j = x.argmin(), x.argmax()
    slope = (Q(y[j])-Q(y[i]))/(Q(x[j])-Q(x[i]))
    intercept = Q(y[i])-slope*Q(x[i])
    linked = all(Q(z) == intercept+slope*Q(s) for s, z in set(zip(x, y)))
    if scale == "difference":
        return linked and rank == 2
    a, d = target.betas
    if linked:
        if not ((a[1] == 0 or np.array_equal(axes[0].z[on]*np.sign(float(slope)), axes[1].z[on]))
                and a[0] == d[0] and a[1]*np.sign(float(slope)) == d[1]):
            return False
        # One calibration slope, one common intercept, two risk remainders.
        count = 1 + int(a[1] != 0) + 2
        if np.all(a == 0) and np.all(x == -y):
            count -= 1
        return rank == 2 + min(len(set(x)), count)
    # Four fitted reference residuals, two functions per score modulo constants.
    # Test every subset for dependence in the exact indicator span.
    groups = [x, y]
    width = [1 + int(beta[1] != 0) for beta in target.betas]
    parent = {}
    def root(v):
        while parent.setdefault(v, v) != v:
            v = parent[v]
        return v
    for s, z in set(zip(*groups)):
        parent[root((0, s))] = root((1, z))
    dim = len(parent) - len({root(v) for v in parent})
    return rank == 3 + min(dim, 1 + sum(min(k, len(set(g))-1)
                                        for g, k in zip(groups, width)))

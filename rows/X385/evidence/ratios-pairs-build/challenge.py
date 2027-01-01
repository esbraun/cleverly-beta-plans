"""Independent calculation on two decisions. Run with the base library."""

from math import fsum, sqrt

import numpy as np

from cleverly.inference._hidden import (
    Node,
    PolicyRecord,
    Population,
    _cuts,
    _groups,
    _shared_views,
    hidden_variance,
)
from cleverly.inference.delta import reference_quantile


def pair(delta=0.0, rng=None, swapped=False):
    i = np.arange(64)
    a, b, c, noise = (i // 2**j % 2 for j in range(4))
    y = (a * noise).astype(float)
    w = np.ones(len(i))
    early = censored = i < 0
    g = np.full((len(i), 2), 0.5)
    if rng is not None:
        w = rng.uniform(0.01, 6, len(i))
        w[7] = 0
        early = i % 13 == 0
        censored = (i % 7 == 0) & ~early
        y[early], y[censored] = 1, np.nan
        g *= rng.uniform(0.3, 1, (len(i), 1))
    if swapped:
        a, b = b, a
    nodes = (
        Node(a, np.full_like(g, 0.5), np.full_like(g, 0.5), w > 0),
        Node(np.where(early, -1, b), g, g, ~early),
    )
    p = Population(i, w, y, (2, None), nodes)
    q = np.full_like(g, 0.2)

    def record(x, z):
        chances = tuple(np.column_stack((v, 1 - v)) for v in (x, z))
        return PolicyRecord(
            p, chances, (q, q), (np.zeros_like(w), np.nan_to_num(y - 0.2))
        )

    half = np.full_like(w, 0.5)
    if rng is None:
        return record(half, half + 0.5), record(half - delta, half - 0.5)
    x, z = rng.uniform(0.1, 0.9, (2, len(i)))
    u = np.where(c, x, x + delta)
    v = np.where(i % 3, 1 - z, z)
    return record(x, z), record(u, v)


def compare(left, right, slopes):
    p = left.population
    ii = p.rows
    a, b = p.nodes

    def coef(r):
        h = p.weights.copy()
        for d, node in zip(r.chances, p.nodes, strict=True):
            h *= np.where(
                node.active, d[ii, node.taken] / node.bounded[ii, node.taken], 0
            )
        return np.where(np.isfinite(p.outcome), h, 0.0)

    x, y = coef(left), coef(right)
    net = slopes[0] * x + slopes[1] * y
    full = {}
    for h in (x, y):
        for node in p.nodes:
            for v in (0, 1):
                f = (h != 0) & (node.taken == v)
                if f.any() and np.ptp(p.outcome[f]) == 0:
                    f &= net != 0
                    if not f.any():
                        continue
                    m = abs(net[f])
                    reach = _cuts(m, m, p.outcome[f], np.full(len(m), 0.2), 0.05)
                    full[frozenset(ii[f])] = (
                        reach / p.weights.sum() / reference_quantile(0.05)
                    ) ** 2
    gs = _groups(left, right, 0.05, slopes)
    views = [[]]
    if sum(slopes):
        shared, views = _shared_views(left, right, 0.05, slopes)
        gs.append((1, 1, shared, 0.0))
    squares = sum(e**2 for _, _, e, _ in gs)
    combined = sum(s * e for _, s, e, _ in gs)
    credit = np.minimum(
        1, np.divide(combined**2, squares, out=np.ones_like(x), where=squares > 0)
    )
    earlier = 0.0
    last = []
    for k, _, e, v in gs:
        pay = max(0.0, v - np.dot(credit, e**2) / p.weights.sum() ** 2)
        if k == 0:
            earlier += pay
        elif pay:
            # The last residual is never zero on a scored row of this fixture.
            last.append((frozenset(ii[e != 0]), pay))

    def price(items):
        pool = dict.fromkeys(sorted(full, key=lambda f: (len(f), sorted(f))), 0.0)
        rest = 0.0
        for rows, v in items:
            for f in pool:
                if rows and rows <= f:
                    pool[f] += v
                    break
            else:
                rest += v
        new = rest + fsum(max(full[f], pool[f]) for f in pool)
        return fsum(v for _, v in items), new

    bills = []
    for view in views:
        extra = [
            (
                frozenset(ii[f]),
                max(0.0, v - np.dot(credit[f], shared[f] ** 2) / p.weights.sum() ** 2),
            )
            for f, v in view
        ]
        bills.append(price(last + extra))
    old, new = map(max, zip(*bills))

    def joined(v):
        return (sqrt(earlier) + sqrt(v)) ** 2

    assert np.isclose(
        joined(old), hidden_variance(left, right, 0.05, slopes), atol=1e-18
    )
    assert old <= new + 1e-16 and new >= fsum(full.values()) - 1e-16
    assert new <= old + fsum(full.values()) + 1e-16
    return (
        joined(old),
        joined(new),
        joined(old + fsum(full.values())),
        fsum(full.values()),
    )


if __name__ == "__main__":
    for d in (0.0, 1e-7):
        for swap in (False, True):
            l, r = pair(d, swapped=swap)
            out = compare(l, r, (1.0, -1.0))
            np.testing.assert_allclose(out, compare(r, l, (1.0, -1.0)), atol=1e-16)
            print("gap", d, "swap visits", swap, "old new always full", *out)
    rng = np.random.default_rng(719058623)
    for k in range(600):
        l, r = pair(rng.choice([0.0, 1e-13, 1e-6, 0.05]), rng, bool(k % 2))
        a, b = ((1.0, -1.0), (2.0, -2.1), (5.1, -4.9))[k % 3]
        out = compare(l, r, (a, b))
        np.testing.assert_allclose(out, compare(r, l, (-b, -a)), rtol=1e-12, atol=1e-16)
    print("600 weighted pairs, two orientations, 3 inequalities OK")
    A, B = frozenset([0, 1]), frozenset([1, 2])
    # A payment in their intersection cannot be counted twice.
    for order in ((A, B), (B, A)):
        levels = {A: 0.2, B: 0.9}
        costs = dict.fromkeys(sorted(order, key=lambda f: (len(f), sorted(f))), 0.0)
        costs[next(iter(costs))] += 0.4
        assert np.isclose(sum(max(levels[f], costs[f]) for f in costs), 1.3)
    print("crossing sets, unique assignment in row order OK")

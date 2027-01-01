"""Two binary visits. Conditional on assignment, vary one common risk on X."""

from itertools import product

import numpy as np
from cleverly.inference import _hidden as h
from cleverly.inference.delta import reference_quantile

# X and Z paths in each baseline stratum. Only the first three X paths
# change risk. One follower in S, none on X in D or T, both values in U.
X = ["11", "10", "01", "00", "10"]
Z = ["00", "00", "10", "10", "10"]
alpha = 0.05
q = 1 - alpha / 2


# Match design and follower mass for the level. The sole follower has
# probability 1 / (s+t). Each mixed group needs two distinct outcomes.
def search():
    cases = []
    for s, d, t in product(range(1, 6), repeat=3):
        if s + d < 3 or t < 2:
            continue
        level = s + t
        early = s + d
        for risk in (0.5, 0.7, 0.8, 0.9):
            error = risk * (s + d + t)
            if risk * max(early, level) <= q * max(early, level) < error:
                cases.append((s + d + t + 3, abs(early - level), s, d, t, -risk))
    print(
        "shortfalls",
        len(cases),
        "smallest (n, mass gap, S,D,T, negative risk)",
        min(cases),
    )
    assert min(cases) == (8, 0, 1, 2, 2, -0.9)


def check(x, z):
    n = len(x.final_score)
    scale = n * reference_quantile(alpha)
    a = x.population.nodes[0].taken
    # The only positive early group is X taking 1 where Z takes 0.
    gap = x.chances[0][:, 1] > z.chances[0][:, 1]
    early_followers = gap & (a == 1) & (x.final_score != 0)
    for first, second, counts in ((x, z, (1, 0)), (z, x, (0, 1))):
        [(mask, full)] = h._full_levels(first, second, alpha, (1.0, -1.0), counts)
        [(k, _, _, reach)] = [
            g for g in h._groups(first, second, alpha, (1.0, -1.0)) if g[-1] > 0
        ]
        assert k == 0 and mask.sum() == 1
        np.testing.assert_array_equal(mask, early_followers)
        assert np.isclose(q * gap.sum(), scale * np.sqrt(reach))
        assert np.isclose(reach, full)
        old = h.hidden_variance(first, second, alpha)
        current = h.hidden_variance(first, second, alpha, level_counts=counts)
        assert np.isclose(np.sqrt(current), np.sqrt(full) + np.sqrt(old))
        print(
            counts,
            "row",
            np.flatnonzero(mask).tolist(),
            "early, level, floor, proposed, base",
            np.round(scale * np.sqrt([reach, full, old, max(full, old), current]), 8),
        )
    return max(full, old)


def smallest():
    s = np.array([0, 1, 1, 2, 2, 3, 3, 4])
    a = np.array([1, 0, 0, 1, 1, 0, 0, 1])
    b = np.array([1, 0, 0, 0, 0, 0, 0, 0])
    y = np.array([0, 0, 1, 0, 1, 0, 1, 1], float)
    i = np.arange(8)

    def node(values, p):
        g = np.tile([1 - p, p], (8, 1))
        return h.Node(values, g, g, i >= 0)

    pop = h.Population(i, np.ones(8), y, (2, None), (node(a, 0.5), node(b, 2 / 3)))

    def record(paths):
        u, v = np.array([list(paths[j]) for j in s], int).T
        p = np.ones((8, 2)) * 0.1
        score = np.where((a == u) & (b == v), np.where(b, 3.0, 6.0), 0.0)
        return h.PolicyRecord(
            pop,
            (np.eye(2)[u], np.eye(2)[v]),
            (p, p),
            (np.zeros(8), y - 0.1),
            final_score=score,
        )

    check(record(X), record(Z))
    print("mass 3 each, union 5, shift", 5 * 0.9, "probability of zero 0.1")


if __name__ == "__main__":
    search()
    smallest()

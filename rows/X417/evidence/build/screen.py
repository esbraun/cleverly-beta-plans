"""Compare partitions and coefficient masks after undoing permutations."""

import numpy as np
from alt import make
from collections import Counter

rng = np.random.default_rng(741701)
cuts = [make(1e-9), make(1e-6)]
n = 480
v = rng.normal(size=n)


def cases():
    for counts in ([320, 160], [474, 6], [460, 12, 5, 3]):
        groups = np.repeat(np.arange(len(counts)), counts)
        indicators = np.eye(len(counts))[groups, 1:].astype("f")
        z = (indicators - indicators.mean(0)) / indicators.std(0)
        for label, x in [
            ("center", v),
            ("year", rng.integers(1990, 2026, n)),
            ("log2", np.exp(v * 2)),
            ("log4", np.exp(v * 4)),
        ]:
            x = x.astype("f")[:, None]
            yield label + str(counts), np.c_[np.ones(n), z, x, z * x]
        yield "dummies" + str(counts), np.c_[np.ones(n), indicators]
        for dx in (1e-4, 1e-6):
            yield (
                "copies" + str(dx) + str(counts),
                np.c_[np.ones(n), v, v[:, None] + dx * indicators.astype(float)],
            )


def read(f, x, w, r, c, u):
    one = np.ones((n, 1))
    groups, mask, bad = f((x[r][:, c] * u)[:, None, :], w[r], one, one)
    g = groups[r.argsort(), 0]
    mapping = {}
    return (
        tuple(mapping.setdefault(i, len(mapping)) for i in g),
        mask[r.argsort(), 0][:, c.argsort()],
        bad[c.argsort()],
    )


def different(a, b):
    return any(not np.array_equal(i, j) for i, j in zip(a, b))


print("12 orders per weight scheme, unit and geometric 1e-4 to 1e4")
for name, x in cases():
    k = x.shape[1]
    stats = Counter()
    for w in (np.ones(n), rng.permutation(np.geomspace(1e-4, 1e4, n))):
        base = [read(f, x, w, np.arange(n), np.arange(k), np.ones(k)) for f in cuts]
        for j in range(12):
            r, c = rng.permutation(n), rng.permutation(k)
            u = np.resize([1.0, -1e3, 0.003, 7.0], k) if j % 2 else np.ones(k)
            a, b = [read(f, x, w, r, c, u) for f in cuts]
            stats["blocks " + str((len(set(a[0])), len(set(b[0]))))] += 1
            stats["lost entries"] += int((a[1] & ~b[1]).sum())
            stats["order old"] += int(different(a, base[0]))
            stats["order new"] += int(different(b, base[1]))
            stats["unresolved"] += int(a[2].any() or b[2].any())
    print(name, dict(+stats))

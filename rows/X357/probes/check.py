"""Cost on originally supported non-boundary intervals with positive followers."""

from read import read, interior
import numpy as np
import sys
from math import ceil

laws = dict(
    rare=(2000, 0.003, 0.2, 0.4),
    confirm=(2000, 0.003, 0.2, 0.4),
    balanced=(2000, 0.3, 0.2, 0.4),
    small=(200, 0.1, 0.2, 0.4),
    overlap=(300, 0.04, 0.2, 0.4),
    modest=(2000, 0.02, 0.1, 0.1),
    moderate=(2000, 0.01, 0.05, 0.1),
    minor=(2000, 0.003, 0.01, 0.4),
    light=(500, 0.02, 0.1, 0.4),
)


def costs(d, flag):
    gone = d[flag]
    keep = d[~flag]
    return (
        f"{gone.seed.nunique()}/{len(gone)}/{gone.hit.sum()} "
        f"left {keep.hit.sum()}/{len(keep)}"
    )


for name in sys.argv[1:]:
    n, p, q, h = laws[name]
    a = interior(read(name))
    d = a[a.m > 0].copy()
    print(
        name,
        "eligible",
        d.seed.nunique(),
        len(d),
        "hits",
        d.hit.sum(),
        "minimum miss removals",
        [max(0, len(d) - int(d.hit.sum() * 100 // k)) for k in (92, 95)],
    )
    print("floors", *[costs(d, (q > 0.01) & (d.m < f)) for f in (5, 10, 20)])
    mass = q * (1 - h) ** (d.t - 1)
    expected = n * p * 0.97 * (0.9 * 0.97 * (1 - h)) ** (d.t - 1)
    print("oracle", costs(d, (mass > 0.01) & (expected < 20)))
    # Second screen at the first decision alone. No prior survival to estimate.
    first = d[d.t == 1].copy()

    def reference_count(row):
        rng = np.random.default_rng([int(row.seed), 7])
        rng.binomial(1, 0.5, n)
        treated = rng.binomial(1, p, n)
        observed = rng.random(n) > 0.03
        assert row.m == sum(treated[observed])
        return np.sum(observed & (treated == 0))

    ref = first.apply(reference_count, axis=1)
    branch = q * q / first.m
    rest = (1 - q) ** 2 / ref
    guard = (q > 0.01) & (first.m < 20) & (ref > 0)
    print(
        "t1",
        first.hit.sum(),
        len(first),
        "majority",
        costs(first, guard & (branch > rest)),
        "truth",
        costs(first, guard & (branch * h * (1 - h) > rest * 0.09)),
    )
    print(
        "pairs",
        first[guard & (branch > rest)]
        .head(1)[["seed", "m", "psi", "lo", "hi"]]
        .to_numpy(),
    )

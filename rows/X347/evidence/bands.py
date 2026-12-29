"""Certify positive variance with two identical histories and opposite outcomes."""

import numpy as np
from cleverly.inference.bootstrap import _bootstrap_draw
from tests.studies import (
    long_horizon_categorical_ltmle_properties as p,
)
from tests.studies import (
    long_horizon_properties as h,
)

keys = h.keys("S2", h.JOINT, p.REPLICATES)
n = keys[0][-1]
# Store inclusion as a bit vector of replications per original unit.
included = np.packbits(
    np.stack(
        [
            np.bincount(
                _bootstrap_draw(n, None, np.random.default_rng(s))[0], minlength=n
            )
            > 0
            for s in np.random.SeedSequence(0).spawn(h.D.B_GATE)
        ]
    ),
    axis=0,
    bitorder="little",
).T.copy()


def cover(idx):
    return int.from_bytes(
        np.bitwise_or.reduce(included[idx], axis=0).tobytes(), "little"
    )


def missing(d):
    y = d.Y.values
    ids = np.flatnonzero(np.isfinite(y))
    a = np.array([d[f"A{t}"].values[ids] for t in range(1, 6)], int)
    w = d.W.values[ids].astype(int)
    l = np.array([d[f"L{t}"].values[ids] for t in range(2, 6)], int)
    code = w
    for col in [*l, *a]:
        code = code * 3 + col
    respond = np.vstack([w >= 2, l]) * 2
    missing = 0
    for mask in [
        (a == 0).all(0),
        (a == 2).all(0),
        (a == respond).all(0),
        (a[:4] == 2).all(0) & (a[4] == 0),
    ]:
        # Both stochastic plans also follow the low path with positive probability.
        ix = np.flatnonzero(mask)
        left = (1 << h.D.B_GATE) - 1
        for hist in np.unique(code[ix]):
            group = ids[ix[code[ix] == hist]]
            left &= ~(cover(group[y[group] == 0]) & cover(group[y[group] == 1]))
            if not left:
                break
        missing |= left
    return missing.bit_count()


total = 0
for i, key in enumerate(keys):
    total += missing(h.draw(key))
    if i % 200 == 0:
        print(i, total, flush=True)
print(len(keys), len(keys) * h.D.B_GATE, total)

"""All orders of four rows. Run once per checkout and compare decision bytes."""

import itertools, hashlib
from types import SimpleNamespace as NS
import numpy as np
from cleverly._model_scope import _row_support
from cleverly.longitudinal import estimator as est


def decisions(x, w, m, s, y, a, observed):
    g, load, fail = _row_support(x, w, m, s)
    data = NS(
        weights=w,
        is_survival=False,
        uncensored_through=lambda h: observed,
        outcome_at=lambda h: y,
        is_held_node=lambda t: False,
        node_kind=lambda t: "categorical",
        treatment=a,
        treatment_levels=((0, 1), (0, 1)),
    )
    fit = NS(
        horizon=2,
        at_risk_levels=None,
        simulation=None,
        steps=(NS(time=2, trained_on=observed, clever=np.ones(len(w))),),
        hazard_clever=None,
        _stacked_rows=None,
        regimen=NS(label="r"),
    )
    hits = []
    for j, bad in enumerate(fail):
        hit = bool(bad)
        for cell in range(m.shape[1]):
            rows = load[:, cell, j]
            blocks = g[:, cell]
            args = (
                [est._level_scale(data, fit, rows)]
                if hasattr(est, "_level_scale")
                else []
            )
            for b in [None, *np.unique(blocks[rows])]:
                if est._level_details(
                    data, fit, rows if b is None else rows & (blocks == b), *args
                ):
                    hit = True
                    break
        hits.append(hit)
    return g, load, fail, hits


if __name__ == "__main__":
    rng = np.random.default_rng(741836)
    digest = hashlib.sha256()
    results = []
    for j in range(64):
        x = np.eye(3)[[0, 1, 2, 0]]
        x[-1, 1] = 10.0 ** rng.uniform(-11, -5)
        x = x @ rng.normal(size=(3, 3))
        w = 10.0 ** rng.uniform(-4, 4, 4)
        m = s = np.ones((4, 1))
        y = rng.choice([0.0, 1.0, 1e-15, 2e6], 4) if j % 2 else rng.integers(2, size=4)
        a = rng.integers(2, size=(4, 2))
        observed = rng.random(4) > 0.15
        if j % 3 == 0:
            w[1] = 0.0
        if j % 7 == 0:
            s[2] = 0.0
        for order in itertools.permutations(range(4)):
            r = list(order)
            units = rng.choice([-1, 1], 3) * 10.0 ** rng.uniform(-4, 4, 3)
            g, l, f, h = decisions(
                (x[r] * units)[:, None, :], w[r], m[r], s[r], y[r], a[r], observed[r]
            )
            digest.update(l.tobytes() + f.tobytes())
            results.extend(h)
    print(digest.hexdigest())
    print(np.packbits(results).tobytes().hex())

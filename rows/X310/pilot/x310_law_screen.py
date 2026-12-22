"""X310: choose the better-supported finite law, blind.

The candidates pull the present law's tables toward support: treatment and ``L2`` probabilities
to ``0.5 + lam (p - 0.5)``, retention to ``1 - kap (1 - p)``; the outcome table stays. The screen
reads one thing only, whether each fit's SE is withheld, and prints nothing else, so the choice
cannot see coverage, ``excess`` or shift. Rule (plan rev 6): the least supported candidate whose
withheld share is at most 1% at every K for every estimator and estimand.

    PYTHONPATH=src:. python x310_law_screen.py --draws 100 [--laws 0.6,0.4;...] [--jobs 4]
"""

from __future__ import annotations

import argparse
import itertools
import warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import x310_pilot as p

LAWS = "1.0,1.0;0.8,0.6;0.6,0.6;0.6,0.4;0.4,0.4;0.4,0.2"
FITS = (("k10", 10, 1), ("k5", 5, 1), ("k2", 2, 3))


def tables(lam: float, kap: float) -> dict[str, np.ndarray]:
    from tests import discrete_law_longitudinal as law

    out = {k: 0.5 + lam * (getattr(law, k) - 0.5) for k in ("G1", "P_L2", "G2")}
    return out | {k: 1.0 - kap * (1.0 - getattr(law, k)) for k in ("C1", "C2")}


def draw(lam: float, kap: float, seed: int):
    import pandas as pd

    from tests import discrete_law_longitudinal as law

    t = tables(lam, kap)
    rng = np.random.default_rng(seed)
    flip = lambda q: rng.binomial(1, q)  # noqa: E731
    w = flip(np.full(p.N, law.P_W[1]))
    a1 = flip(t["G1"][w])
    c1 = flip(t["C1"][w, a1])
    l2 = flip(t["P_L2"][w, a1])
    a2 = flip(t["G2"][w, a1, l2])
    c2 = flip(t["C2"][w, a1, l2, a2])
    y = flip(law.Q[w, a1, l2, a2])
    names = ("W", "A1", "C1", "L2", "A2", "C2", "Y")
    f = pd.DataFrame(dict(zip(names, (w, a1, c1, l2, a2, c2, y), strict=True))).astype(float)
    f.loc[c1 == 0, ["L2", "A2", "C2", "Y"]] = np.nan
    f.loc[c2 == 0, "Y"] = np.nan
    return f


def task(args):
    lam, kap, est, d = args
    base = (5, round(100 * lam), round(100 * kap), p.ESTIMATORS.index(est), d)
    frame = draw(lam, kap, p._seed(*base))
    names = p.IPSI_ESTIMANDS if est == "ipsi" else p.STATIC_ESTIMANDS
    count = Counter()
    for name, k, splits in FITS:
        for s in range(splits):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                fit = p.fit_sequential(est, "cs", frame, k, 1, p._seed(*base, k, s))
            for i, row in enumerate(p._rows(fit.to_frame(), dict.fromkeys(names, 0.0))):
                count[name, i, "fits"] += 1
                count[name, i, "withheld"] += row["se"] is None
    return (lam, kap, est), count


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--draws", type=int, default=100)
    parser.add_argument("--laws", default=LAWS)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    laws = [tuple(float(x) for x in pair.split(",")) for pair in args.laws.split(";")]
    grid = [
        (*g[0], *g[1:])
        for g in itertools.product(laws, ("ltmle", "sdr", "ipsi"), range(args.draws))
    ]
    total: dict = {}
    with ProcessPoolExecutor(args.jobs) as pool:
        for key, count in pool.map(task, grid, chunksize=8):
            total.setdefault(key, Counter()).update(count)
    print("| lam, kap | estimator | k10 | k5 | k2 |\n| --- | --- | --- | --- | --- |")
    for (lam, kap, est), c in total.items():
        cells = [
            " / ".join(f"{100 * c[n, i, 'withheld'] / c[n, i, 'fits']:.1f}%" for i in (0, 1))
            for n, _, _ in FITS
        ]
        print(f"| {lam}, {kap} | {est} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()

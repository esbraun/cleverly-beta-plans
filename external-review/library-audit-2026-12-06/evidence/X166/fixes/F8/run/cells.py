"""Write ``cells-base.json``, ``cells-check.json`` and ``cells-final.json`` for the X166-F8 GLM grid.

Every cell runs ``treatment_learner=GLM()`` on the binned density of an MTP fit (``default="glm"``,
``cases_ext.py``), on the X106 D law (``tfix.py``).  ``B`` is the requested density bins: 20, or the
library default at that ``n`` (``default_density_bins``), or a high count; ``P`` sets the width
(``width = P + 3`` at two nodes).  The plan is plans ``external-review/library-audit-2026-12-06/evidence/X166/fixes/F8/plan.md``.
"""
import itertools
import json

DEFAULT_B = {2000: 26, 2500: 28, 3000: 30, 5000: 35, 7500: 40, 10000: 44, 15000: 50, 20000: 55}
BASE = dict(T=2, R=2, H=1, default="glm")


def cell(set_, mode, est, n, B, folds, P=2, jobs=1, **extra):
    tag = "".join(f"-{k}{v}" for k, v in sorted(extra.items()))
    ident = f"{set_[0]}-{est}-n{n}-B{B}-F{folds}-P{P}-j{jobs}{tag}-{mode}"
    return dict(BASE, id=ident, est=est, n=n, B=B, folds=folds, P=P, jobs=jobs, mode=mode,
                cost=round(n * B * (B + P + 3) * folds ** 0.3 / 1e5, 1), **extra)


ESTS = ("mtp", "sdr_mtp")
base, check, final = [], [], []
for est, n, which, folds, P in itertools.product(ESTS, (2000, 5000, 20000), ("20", "default"), (1, 3), (2, 12)):
    base.append(cell("base", "traced", est, n, 20 if which == "20" else DEFAULT_B[n], folds, P))
for est in ESTS:
    base += [
        cell("base", "traced", est, 5000, 140, 3),  # high bins: the B^2 column term dominates
        cell("base", "traced", est, 5000, 35, 3, P=14),  # width 17
        cell("base", "traced", est, 5000, 35, 3, T=4),  # four nodes
    ]
    for jobs in (2, 4):
        base += [cell("base", mode, est, 5000, 35, 3, jobs=jobs) for mode in ("traced", "rss")]
    base += [cell("base", "rss", est, n, DEFAULT_B[n], 3) for n in (2000, 5000, 20000)]
    check += [cell("check", "traced", est, n, DEFAULT_B[n], 3, P) for n in (2500, 10000) for P in (2, 12)]
    check.append(cell("check", "rss", est, 10000, DEFAULT_B[10000], 3))
    # No classifier-route cell: GLM() as the classifier ratio's learner is singular on this law at
    # n 2,000 and 20,000 (smoke of 2026-12-15), so the GLM allowance covers the binned route only.
check.append(cell("check", "traced", "mtp", 20000, 55, 1, P=50))
# Second pass (implementation review of 2026-12-15): four regimens, as on the audit's own law, so
# that GLM_RANGE reaches the plan counts the registered MTP fits use.
for est in ESTS:
    base += [cell("base", "traced", est, n, DEFAULT_B[n], folds, R=4)
             for n in (5000, 20000) for folds in (1, 3)]
    base.append(cell("base", "rss", est, 20000, DEFAULT_B[20000], 3, R=4))
final += [
    cell("final", "traced", "mtp", 7500, 40, 3, P=6),
    cell("final", "traced", "sdr_mtp", 15000, 50, 1),
    cell("final", "traced", "mtp", 3000, 80, 3, P=10),
    cell("final", "rss", "mtp", 7500, 40, 3, P=6),
]
for name, cells in (("base", base), ("check", check), ("final", final)):
    assert len({c["id"] for c in cells}) == len(cells), name
    with open(f"cells-{name}.json", "w") as fh:
        json.dump(cells, fh, indent=1)
    print(name, len(cells), "cells, cost", round(sum(c["cost"] for c in cells)))

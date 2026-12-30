"""Supplementary diagnostic data for the unconditioned hazard gates."""

from pilot import run, sys
from tests.studies.x334_fits import cells, h, fit_one

specs = [
    x for x in cells(h.STUDY.slug) if x.family in ("root_n_and_efficiency", "double_robustness")
]


def fit(label, seed, i):
    spec = next(x for x in specs if x.key == label)
    base, shown, d = fit_one((spec, i), seed)
    for r in base:
        r["name"] = r.pop("cell")
    return [dict(**r, lost=0) for r in base]


if __name__ == "__main__":
    for j, spec in enumerate(specs):
        if j % 4 == int(sys.argv[1]):
            run(spec.key, fit, 200)

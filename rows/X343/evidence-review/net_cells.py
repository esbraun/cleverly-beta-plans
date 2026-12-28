"""What each netting withholds in the cells of the new study and of projection-thin-cells.

Usage: python net_cells.py FITS CELL ..., from a cleverly-tmle checkout with src, the root
and this folder on PYTHONPATH, and BEFORE set (net_before.py).  It draws the first attempt of each
replicate: of the pilot stream in the new study, and of the declared stream in projection-thin-cells.
"""

import os
import sys
import warnings

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"

import pandas as pd
from joblib import Parallel, delayed
from net_variants import MODES, read


def one(name, replicate):
    warnings.simplefilter("ignore")
    from cleverly.exceptions import CleverlyError
    from tests.studies import projection_thin_cells as thin
    from tests.studies import working_model_few_events as study

    if name in study.CELLS:
        laws, law = study.laws, study.CELLS[name].law
    elif name in study.THIN_CELLS:
        laws, law = study.thin_laws, study.THIN_CELLS[name].law
    else:
        laws, law = thin.laws, thin.CELLS[name].law
    if name in thin.CELLS:
        rng = thin.sample_rng(name, replicate, 0)
    else:
        rng = study.sample_rng(name, replicate, 0, study.PILOT_SEED)
    frame = laws.draw(law, rng)
    try:
        fit = laws.fit(law, frame)
    except CleverlyError:
        return []
    if name in study.CELLS:
        estimates, case = laws.estimates(law, fit), laws.classify(law, frame)
    else:
        estimates = dict(zip(laws.truths(law), fit.estimates.values(), strict=True))
        case = "none"
    return [
        {"estimate": key, "case": case} | read(estimate)
        for key, estimate in estimates.items()
        if estimate.deciding and study.before(estimate) is not None
    ]


if __name__ == "__main__":
    for name in sys.argv[2:]:
        found = Parallel(4)(delayed(one)(name, k) for k in range(int(sys.argv[1])))
        rows = pd.DataFrame([row for fit in found for row in fit])
        for key, own in rows.groupby("estimate", sort=False):
            held = own[list(MODES)] > 0.1
            print(name, key, "shown by main", len(own), "withheld", held.sum().to_dict(), end=" ")
            for case in ("silent", "varies"):
                at = own["case"] == case
                print(f"| {case} {at.sum()}", held[at].sum().to_dict(), end=" ")
            print()

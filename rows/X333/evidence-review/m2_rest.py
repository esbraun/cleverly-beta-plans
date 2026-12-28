"""M2: the redraw of the one lost attempt, and the delete-one refits of the replicate study's MSM cells."""
import sys, os
sys.path.insert(0, os.getcwd())
import numpy as np
from tests.studies import projection_thin_cells as P, replicate_thin_projections as R
c = P.CELLS["in_sample_msm_24"]
for attempt in (0, 1):
    f = P.laws.draw(c.law, P.sample_rng(c.name, 5077, attempt)); print("5077 attempt", attempt, f[f.V == 1].groupby("A").size().to_dict())
    try:
        r = P.laws.fit(c.law, f); print({k: (e.psi, e.supplies_inference, e.inference) for k, e in r.estimates.items()})
    except Exception as x: print(type(x).__name__, x)
for name in ("jack_msm", "refit_msm"):
    low = 99
    for i in range(R.CELLS[name].kept):
        f = R.laws.draw(R.CELLS[name].law, R.sample_rng(name, i, 0)); t = f[f.V == 1].groupby(["psu", "A"]).size().unstack(fill_value=0)
        low = min(low, int((t.sum() - t).to_numpy().min()))
    print(name, "fewest rare rows in an arm after dropping one unit", low)

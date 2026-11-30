"""Review 13: a spot check of rev 8.6's moved static limits in cleverly-tmle's population mode.

Reads, never edits, the cleverly-tmle checkout (4f325646d plus its uncommitted step-5 work).  Fits
each cell in sample on the grid, as test_mediation_static_design._fit does, and prints its limit in
efficient SD, to compare with `limits86_S.txt` and `limits86_S0.txt`.
Usage: PYTHONDONTWRITEBYTECODE=1 python -I code_population_limits.py /home/user/cleverly-tmle
"""
import sys
import warnings

root = sys.argv[1]
sys.path[:0] = [root, root + "/src"]
import numpy as np  # noqa: E402
from tests.studies import _mediation_static_law as law  # noqa: E402

CELLS = {"S": ("g2+b1", "g1+b1", "g1+q3", "q1+b1"), "S0": ("g2+b4", "g1+b4")}
for name, cells in CELLS.items():
    model = law.LAWS[name]
    frame = law.grid(model)
    w = frame["weight"].to_numpy(); w = w / w.sum()
    data = law.mediation_data(model, frame)
    effects = law.effect_names(model)

    def fit(cell):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            return law.engine(model, cell, seed=0, population=True).fit(data)

    truth = fit("truth")
    sd = np.array([np.sqrt(np.sum(w * truth[e].influence_curve ** 2) / 2000) for e in effects])
    tv = np.array([truth[e].psi for e in effects])
    for cell in cells:
        res = fit(cell)
        lim = (np.array([res[e].psi for e in effects]) - tv) / sd
        print(f"{name} {cell:6s} " + " ".join(f"{x:+.3f}" for x in lim), flush=True)

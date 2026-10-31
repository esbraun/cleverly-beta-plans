"""Throwaway-seed calibration pilot for X11 PR C: the two rule-learner positives at n = 2,000.

Each draw fits the declared rule learner, its fold-locality control (``ValidationRowRule``) and
the plug-in rule on the same sample and fold seed (``_learned_rule_learners_law.measured``).

Usage: python X11-C-calibration-pilot.py OUT DRAWS [N [CELLS]]  (run from the cleverly-tmle
root with PYTHONPATH=.:src and one thread per numerical library). The declared pilot is N = 2000
for both cells (stream offset 0). Any other N, such as the size check N = 4000, adds 10 to the
cell index (blip 10, weighted_classification 11), so no draw repeats the declared pilot's. The
size check ran both losses, 2,000 draws each; the review's extra 2,000 blip draws and its
n = 1,000 draws used other labels.
"""
import sys, time
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import _learned_rule_learners_law as law, _learned_rule_law as base
OUT, DRAWS = sys.argv[1], int(sys.argv[2])
N = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
CELLS = sys.argv[4].split(",") if len(sys.argv) > 4 else list(law.LOSSES)
OFFSET = 0 if N == 2000 else 10
LABEL = 20263299  # no declared stream reads this label
def one(cell, i):
    k = law.LOSSES.index(cell) + OFFSET
    s, f = np.random.SeedSequence([LABEL, k, i]).generate_state(2)
    frame = base.draw(law.LAW, N, int(s))
    t = time.perf_counter()
    try:
        m = law.measured(frame, cell, int(f), control=True)
    except Exception as exc:  # recorded, not hidden
        return {"cell": cell, "i": i, "error": repr(exc), "seconds": time.perf_counter() - t}
    e, c = m.result.estimates[law.ESTIMAND], m.control.estimates[law.ESTIMAND]
    return {"cell": cell, "i": i, "truth": m.truth.truth, "estimate": float(e.psi),
            "se": float(e.std_error), "oracle_se": m.truth.oracle_se,
            "control_truth": m.control_truth.truth, "control_estimate": float(c.psi),
            "control_se": float(c.std_error), "plug_in_truth": m.plug_in_truth,
            "plug_in_estimate": m.plug_in_estimate,
            "rows_checked": m.truth.rows_checked, "control_rows_checked": m.control_truth.rows_checked,
            "warn": m.warnings, "control_warn": m.control_warnings,
            "g_floor": law.propensity_floor(m.result), "g_lower": m.result.config.g_bounds[0],
            "seconds": time.perf_counter() - t, "error": ""}
for cell in CELLS:
    t = time.time()
    rows = Parallel(n_jobs=4, batch_size=4)(delayed(one)(cell, i) for i in range(DRAWS))
    pd.DataFrame(rows).to_parquet(f"{OUT}/{cell}.parquet" if N == 2000 else f"{OUT}/{cell}_n{N}.parquet")
    print(cell, N, DRAWS, "draws done", round(time.time() - t), "s", flush=True)

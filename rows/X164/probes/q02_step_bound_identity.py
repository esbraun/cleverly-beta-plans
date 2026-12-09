"""X164 findings review q02: LTMLE ``step_bound=`` on the bootstrap fast path.

Run from the cleverly-tmle root.  The fast replicate at the identity resample (every row once)
must reproduce the fit's own estimates and SEs.  With ``step_bound=1e-4`` it does not, because
``FrequencyReplicate._targeted`` calls ``_fluctuate_node`` without ``step_bound``,
``step_search``, ``iterate`` or ``stopping``.
"""
from __future__ import annotations

import runpy
import sys

import numpy as np

sys.argv = [sys.argv[0], "__none__"]
q01 = runpy.run_path(__file__.replace("q02_step_bound_identity.py", "q01_fast_path_options.py"))

for settings in ({}, {"step_bound": 1e-4}):
    model, result, rep = q01["fit"]("LTMLE", settings)
    fast = rep(np.arange(result.data.n))
    frame = result.to_frame().set_index("estimand")
    worst = max(abs(fast[k][0] - frame.loc[k, "psi"]) for k in fast)
    print("LTMLE", settings or "default", "fast path:", rep is not None,
          "| max |fast(identity) - reported psi| =", f"{worst:.3e}",
          "| ey_regimen[low] reported", f"{frame.loc['ey_regimen[low]', 'psi']:.5f}",
          "fast", f"{fast['ey_regimen[low]'][0]:.5f}")

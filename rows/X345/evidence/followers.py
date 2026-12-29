"""Last observed level in the registered two-visit rule and repeated rule."""

from importlib import import_module
from time import process_time

import numpy as np

for key in (
    "ltmle_survival",
    "ltmle_survival_crossfit",
    "ltmle",
    "ltmle_crossfit",
    "longitudinal_msm",
    "ltmle_repeated",
    "longitudinal_sdr",
):
    m = import_module("tests.studies.canonical_" + key)
    for s in m.STUDY.scenarios:
        if key == "longitudinal_sdr" and s in (m.MTP, m.POLICY):
            continue
        hits = []
        least = np.inf
        for rep in range(m.PRIMARY_REPLICATES):
            f, _ = m.draw_scenario(s, m.PRIMARY_N, rep)
            x = {c: f[c].to_numpy() for c in f}
            ok = x["A1"] == 1
            for t in range(2, 4 if key == "ltmle_repeated" else 3):
                a = x[f"A{t}"]
                if key == "ltmle_repeated":
                    rule = x[f"Y{t - 1}"] > 0
                else:
                    rule = x["L2"] > 0
                    if "Y1" in x:
                        ok &= x["Y1"] == 0
                y = x.get("Y", x.get(f"Y{t}"))
                ok &= (a == rule) & np.isfinite(y)
                for level in (0, 1):
                    z = y[ok & (a == level)]
                    if len(z) and np.ptp(z) <= 8 * np.finfo(float).eps * np.nanmax(
                        abs(y)
                    ):
                        hits.append((rep, t, level, len(z)))
                    least = min(least, len(z))
        print(key, s, m.PRIMARY_REPLICATES, least, len(hits), hits[:20], process_time())

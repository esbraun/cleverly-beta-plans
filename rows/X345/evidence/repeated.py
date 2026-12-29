"""Read repeated-outcome streams in declaration order, starting with small n."""

import time

import numpy as np
from tests.studies import ltmle_repeated_properties as l
from tests.studies import sdr_repeated_properties as s

for m in (s, l):
    for spec in sorted(m.FIT_SETS, key=lambda p: p[-1]):
        family, config, R = spec
        if R > 10000:
            continue
        hits = []
        for (p,) in m._payloads((spec,)):
            f = m._draw(p)
            x = {c: f[c].to_numpy() for c in f}
            for rev in range(1 + (family == "rule_necessity")):
                keep = x["A1"] == 1
                for t in (2, 3):
                    a = x[f"A{t}"]
                    y = x[f"Y{t}"]
                    keep &= (a == ((x[f"Y{t - 1}"] > 0) ^ bool(rev))) & np.isfinite(y)
                    for j in (0, 1):
                        z = y[keep & (a == j)]
                        if len(z) and np.ptp(z) <= 8 * np.finfo(float).eps * np.nanmax(
                            abs(y)
                        ):
                            hits.append((p[2], t, j, len(z), rev))
        print(m.STUDY.slug, spec, len(f), len(hits), hits, time.process_time())

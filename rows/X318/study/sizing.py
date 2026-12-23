"""Sizing pilot of snmm-clustered-thin: 4,000 kept fits of each gated cell on the pilot's own root.

usage: python sizing.py OUT.parquet [JOBS] [KEPT]   (run from a cleverly-tmle checkout, one BLAS thread)
"""
import sys
sys.path.insert(0, ".")
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import snmm_clustered_thin as study, snmm_near_floor as near
from tests.studies.evidence.inference import clopper_pearson

out, jobs, size = sys.argv[1], int((sys.argv[2:] or [4])[0]), int((sys.argv[3:] or [4000])[0])


def one(name, index):
    cell = study.CELLS[name]
    kept = study.kept_fit(cell, lambda a: study.sample_rng(name, index, a, study.PILOT_SEED))
    return [
        dict(cell=name, estimate=e, reading=r, replicate=index, error=v["estimate"] - study.TRUTHS[e],
             std_error=v["std_error"], covered=v["low"] <= study.TRUTHS[e] <= v["high"],
             width=v["high"] - v["low"], df=v["df"], deciding=kept.deciding[e], attempts=kept.attempts,
             withheld=kept.lost["withheld"], unclassified=kept.lost["unclassified"], band_lost=kept.band_lost)
        for (e, r), v in kept.readings.items()
    ]


rows = Parallel(jobs, batch_size=20)(delayed(one)(n, i) for n in study.PRIMARY_CELLS for i in range(size))
rows = pd.DataFrame([r for part in rows for r in part])
rows.to_parquet(out)
for (cell, estimate), g in rows.groupby(["cell", "estimate"], sort=False):
    line = [f"{cell:9s} {estimate:9s}"]
    for reading, h in g.groupby("reading", sort=False):
        ci = clopper_pearson(int(h.covered.sum()), len(h), confidence_level=0.99)
        line.append(f"{reading} {h.covered.mean():.4f} ({ci.low:.4f}, {ci.high:.4f})")
    s = g[g.reading == "deciding"]
    w = g[g.reading == "fit_wide"]
    if len(w):
        line.append(f"width {np.mean(s.width.to_numpy() / w.width.to_numpy()):.4f}")
    line += [f"se {near.rms_ratio(s.error.to_numpy(), s.std_error.to_numpy()):.4f}",
             f"K median {s.deciding.median():.2f} min {s.deciding.min():.2f} below3.8 {(s.deciding < 3.8).mean():.4f}",
             f"t {s.df.notna().mean():.4f}"]
    print("  ".join(line))
first = rows.drop_duplicates(["cell", "replicate"])
print(first.groupby("cell", sort=False)[["attempts", "withheld", "unclassified", "band_lost"]].sum())

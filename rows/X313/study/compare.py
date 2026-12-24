"""Read the paired probe of plan 5.3 (probe.py) for one study, cell by cell.

usage: python compare.py SLUG BASEDIR HEADDIR CHECKOUT

Per cell: whether the base run gives the committed rows back, the share of intervals the rule moves, the median width head over
base, and the coverage of the committed rows with the forecast after the change: the committed coverage plus the paired change.
A cell the rule does not move prints nothing but its count.
"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

def ratio(se, estimate):
    return np.sqrt((se ** 2).mean()) / estimate.std()


slug, base, head, repo = sys.argv[1], *map(Path, sys.argv[2:5])
folder = repo / "tests" / "canonical" / slug.replace("-", "_")
for part in ("primary", "properties"):
    if not (base / f"{slug}-{part}.parquet").exists():
        continue
    old, new = (pd.read_parquet(d / f"{slug}-{part}.parquet") for d in (base, head))
    keys = [c for c in ("implementation", "scenario", "property", "cell", "estimand", "arm", "n", "replicate") if c in old]
    assert not old.duplicated(keys).any(), f"{slug} {part}: {keys} do not name a row; columns {list(old)}"
    joined = old.merge(new, on=keys, suffixes=("", "_head"), how="outer", indicator=True)
    lone = joined[joined._merge != "both"]
    if len(lone):
        print(f"{part}: {len(lone)} rows in one build alone")
    joined = joined[joined._merge == "both"]
    name = "replicates" if part == "primary" else "property-replicates"
    found = sorted(folder.glob(f"{name}*.parquet")) + sorted(folder.glob(f"{name}*.csv*"))
    kept = pd.concat([pd.read_parquet(f) if f.suffix == ".parquet" else pd.read_csv(f) for f in found]) if found else None
    if "ci_lower" not in joined:  # property rows keep the standard error and the hit alone
        z = 1.96
        for tag in ("", "_head"):
            joined["ci_lower" + tag] = joined["estimate" + tag] - z * joined["std_error" + tag]
            joined["ci_upper" + tag] = joined["estimate" + tag] + z * joined["std_error" + tag]
    by = [k for k in keys if k != "replicate"]
    still = 0
    for cell, rows in joined.groupby(by, dropna=False):
        low, high = rows.ci_lower, rows.ci_upper
        moved = (rows.covered != rows.covered_head) | ~(np.isclose(low, rows.ci_lower_head, rtol=1e-9) & np.isclose(high, rows.ci_upper_head, rtol=1e-9))
        same = np.isclose(rows.estimate, rows.estimate_head, rtol=1e-9).all()
        if same and not moved.any():
            still += 1
            continue
        width = ((rows.ci_upper_head - rows.ci_lower_head) / (high - low)).median()
        change = rows.covered_head.mean() - rows.covered.mean()
        line = f"{' '.join(map(str, cell)):70s} rows {len(rows)} moved {moved.mean():.2f} width {width:.3f} cov {rows.covered.mean():.3f} -> {rows.covered_head.mean():.3f} SE/SD {ratio(rows.std_error, rows.estimate):.3f} -> {ratio(rows.std_error_head, rows.estimate_head):.3f}"
        if kept is not None and set(by) <= set(kept):
            pool = kept
            for k, v in zip(by, cell):
                pool = pool[pool[k] == v]
            again = rows.merge(pool, on="replicate", suffixes=("", "_kept"))
            close = np.isclose(again.std_error, again.std_error_kept, rtol=1e-6).mean() if len(again) else float("nan")
            line += f" | committed {pool.covered.mean():.4f} on {len(pool)}, forecast {pool.covered.mean() + change:.4f}, base repeats it {close:.2f}"
        if not same:
            line += " ESTIMATE MOVED"
        print(line)
    print(f"{part}: {still} cells unmoved")

"""How much wider each new-rule contrast's SE must be, on average, before its study's verdict turns.

    python contrast_margins.py --output OUT [STUDY ...]

Reads OUT/scan. For every scanned group that takes the new rule it multiplies the committed SEs of
that study's new-rule groups by F, on a grid, and judges the study again with `covered` held fixed.
A primary group turns when its 99% SE-ratio limit times F passes the margin. Prints, per group, the
smallest turning F beside the inflation (reported SE over the curve's SE) of the scanned refits.
Writes OUT/margins.csv.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from tests.studies.evidence import asymmetric_audit as audit
from tests.studies.evidence import band_rerun, interval_audit

GRID = (1.005, 1.01, 1.02, 1.03, 1.05, 1.075, 1.1, 1.15, 1.2, 1.3, 1.5)


def primary(record, g):
    table = pd.read_csv(record.artifact("performance-tests.csv"))
    scenario, estimand = g.key.split("/", 1)
    mine = table[(table.scenario == scenario) & (table.estimand == estimand) & table.implementation.eq(record.implementation)]
    if len(mine) != 1:
        return np.nan, f"{len(mine)} performance rows"
    r = mine.iloc[0]
    # The bootstrap limits and the ratio scale with the mean SE.
    top = {c: float(r[c]) for c in ("se_ratio", "se_ratio_ci_upper") if c in r}
    margin = float(r["se_ratio_margin_upper"])
    return margin / max(top.values()), f"passed {r['passed']}, ratio {top['se_ratio']:.3f}, limit {top['se_ratio_ci_upper']:.3f}, margin {margin}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    out = []
    path = a.output / "margins.csv"
    if path.exists():
        out = pd.read_csv(path).to_dict("records")
    done = {r["study"] for r in out}
    for scan in sorted((a.output / "scan").glob("*/contrast.csv*")):
        slug = scan.parent.name
        if (a.studies and slug not in a.studies) or slug in done:
            continue
        rows = pd.read_csv(scan)
        rows = rows[rows.scale == "skew_t"]
        rows = rows[rows.groupby("group").replicate.transform("size") > 0]
        if rows.empty:
            continue
        record = band_rerun.record_for(slug)
        study = audit._load(record)
        groups = {g.key: g for g in study.groups}
        shares = pd.read_csv(scan).groupby("group").scale.apply(lambda s: (s == "skew_t").mean())
        found, families = {}, set()
        for key in rows.group.unique():
            if key not in groups:
                found[key] = (np.nan, "not read by the audit")
            elif groups[key].kind == "truth":
                found[key] = primary(record, groups[key])
            else:
                families.add(key.split("/", 1)[0])
        props = [k for k in rows.group.unique() if k in groups and groups[k].kind != "truth"]
        if props:
            for key in props:
                found[key] = (np.inf, "")
            for f in GRID:
                new = study.committed.copy()
                new["std_error"] = new["std_error"].astype(float)
                for key in props:
                    new.loc[groups[key].index, "std_error"] *= f
                for flip in interval_audit._moved_verdicts(record, study.committed, new, sorted(families)):
                    hit = [k for k in props if k == flip] or [flip + " (other cell)"]
                    for k in hit:
                        if not np.isfinite(found.get(k, (np.inf, ""))[0]):
                            found[k] = (f, "")
        for key, (need, note) in found.items():
            d = rows[rows.group == key]
            ratio = (d.std_error / d.curve_se).to_numpy(float) if len(d) else np.array([np.nan])
            width = ((d.shipped_upper - d.shipped_lower) / (d.normal_upper - d.normal_lower)).to_numpy(float) if len(d) else np.array([np.nan])
            out.append(dict(study=slug, group=key, new_rule=shares.get(key, np.nan), needed=need, mean=ratio.mean(),
                            upper=ratio.mean() + 4 * ratio.std() / np.sqrt(len(ratio)), largest=ratio.max(),
                            added=float((d.added_variance > 0).mean()) if len(d) else np.nan,
                            width=width.mean(), note=note))
        pd.DataFrame(out).to_csv(path, index=False)
        print(slug, len(found), "smallest needed", np.nanmin([v[0] for v in found.values()]), flush=True)


if __name__ == "__main__":
    main()

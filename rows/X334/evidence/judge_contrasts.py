"""Judge every refitted contrast by its study's own rule (plan section 5).

    python judge_contrasts.py --output OUT [STUDY ...]

It reads OUT/full/<study>/contrast.csv. A refit gives each side's half-width and the total SE as
multiples of the SE of the curve. Those multiples are put on the committed estimate and SE, so a
later change to the fit itself (a replay mismatch) does not enter. Property cells are then judged
by the study's `summarize_properties` before and after. Primary groups print the 99% limits of
coverage and the ratio of the mean SE to the SD before and after, against the study's margins.
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, ".")
from tests.studies.evidence import asymmetric_audit as audit
from tests.studies.evidence import band_rerun, interval_audit
from tests.studies.evidence.inference import clopper_pearson


def judge(slug, rows):
    record = band_rerun.record_for(slug)
    study = audit._load(record)
    groups = {g.key: g for g in study.groups}
    new = None if study.committed is None else study.committed.copy()
    families, out = set(), []
    z = audit._z(record.margins.alpha)
    for key, d in rows.groupby("group"):
        if key not in groups:
            out.append(dict(study=slug, group=key, note="not read by the audit"))
            continue
        g = groups[key]
        d = d.drop_duplicates("replicate").set_index("replicate").reindex(g.rows.index)
        est, se, truth = (audit._values(g, c) for c in ("estimate", "std_error", "truth"))
        curve = d.curve_se.to_numpy(float)
        low = est - se * (d.estimate - d.shipped_lower).to_numpy(float) / curve
        high = est + se * (d.shipped_upper - d.estimate).to_numpy(float) / curve
        total = se * d.std_error.to_numpy(float) / curve
        gone = ~np.isfinite(low + high + total)
        before = g.rows["covered"].to_numpy(int)
        covered = np.where(gone, before, (low <= truth) & (truth <= high)).astype(int)
        total = np.where(gone, se, total)
        rejected = None
        if "rejected" in g.rows and g.rows["rejected"].notna().all():
            old = g.rows["rejected"].to_numpy(float)
            rejected = np.where(gone, old, (low > 0) | (high < 0))
            if audit._null_coverage(g, z):
                covered = 1 - rejected.astype(int)
        a, b = (clopper_pearson(int(c.sum()), len(c), confidence_level=0.99) for c in (before, covered))
        sd = est.std(ddof=1)
        out.append(dict(study=slug, group=key, kind=g.kind, replicates=len(d), missing=int(gone.sum()),
                        added=float((d.added_variance > 0).mean()), new_rule=float((d.scale == "skew_t").mean()),
                        coverage_before=before.mean(), coverage_after=covered.mean(),
                        low_before=a.low, low_after=b.low, high_after=b.high,
                        se_before=se.mean() / sd, se_after=total.mean() / sd,
                        rejects_before=np.nan if rejected is None else old.mean(),
                        rejects_after=np.nan if rejected is None else rejected.mean()))
        if g.kind == "truth":
            floor = record.margins.coverage_floor
            if (a.low >= floor) != (b.low >= floor):
                print("MOVED", slug, key, a, b)
            continue
        families.add(key.split("/", 1)[0])
        new.loc[g.index, "covered"] = covered
        new["std_error"] = new["std_error"].astype(float)
        new.loc[g.index, "std_error"] = total
        if rejected is not None:
            new.loc[g.index, "rejected"] = rejected.astype(new["rejected"].dtype)
    if families:
        flips = interval_audit._moved_verdicts(record, study.committed, new, sorted(families))
        for flip in flips:
            print("MOVED", slug, flip)
        print(slug, "property families", sorted(families), "moved", len(flips), flush=True)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("studies", nargs="*")
    parser.add_argument("--output", type=Path, required=True)
    a = parser.parse_args()
    table = []
    for path in sorted((a.output / "full").glob("*/contrast.csv*")):
        if not a.studies or path.parent.name in a.studies:
            table += judge(path.parent.name, pd.read_csv(path))
    pd.DataFrame(table).round(4).to_csv(a.output / "judged.csv", index=False)
    print(pd.DataFrame(table).round(4).to_string())


if __name__ == "__main__":
    main()

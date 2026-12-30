"""One row per cell from the files of ``screen.py``: the sums that step A reads.

    python collect.py --input D --output screen-1.csv.gz
"""
import argparse
from pathlib import Path
import pandas as pd


def cells(path):
    d = pd.read_parquet(path)
    key = {c: d[c].iloc[0] for c in ("fit", "design", "sizes", "clusters", "cpu")}
    lost = int((d.lost != "").sum())
    d = d[d.lost == ""]
    out = []
    for (name, kind), g in d.groupby(["estimand", "kind"]):
        moved = int((g.shown.astype(bool) != g.was_shown.astype(bool)).sum())
        s = g[g.shown.astype(bool)]
        f = s[s.flagged.astype(bool)]
        out.append(key | dict(
            estimand=name, kind=kind, fitted=len(g), lost=lost, shown=len(s), status_moved=moved, flagged=len(f),
            new=s.se.sum(), old=s.old.sum(), new2=(s.se**2).sum(), old2=(s.old**2).sum(), cross=(s.se * s.old).sum(),
            new_flagged=f.se.sum(), old_flagged=f.old.sum(),
            covered=int(s.covered.astype(bool).sum()), was_covered=int(s.was_covered.astype(bool).sum()),
            uncovered=int((s.was_covered.astype(bool) & ~s.covered.astype(bool)).sum())))
    return out


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--input", type=Path, required=True); p.add_argument("--output", type=Path, required=True)
    a = p.parse_args(); files = sorted(a.input.glob("*.parquet"))
    out = pd.DataFrame([row for f in files for row in cells(f)])
    out.to_csv(a.output, index=False, float_format="%.10g")
    print(len(files), "configurations,", len(out), "cells, status moved", int(out.status_moved.sum()), ", CPU-hours",
          round(out.drop_duplicates(["fit", "design", "sizes", "clusters"]).cpu.sum() / 3600, 2))

"""Read a finished S-l2 or S-l3 run's looks again with the bias test's correct variance.

    PYTHONPATH=src:. python bias_replay.py {s-l2,s-l3} RUN GATES [--jobs 4]

The study's bias bounds are mean +- z S/sqrt(n) against a margin of 0.25 S, with S the estimated
spread. The margin's own error changes the variance of mean -+ 0.25 S to sigma^2/n times

    v = 1 + 0.25^2 (kurtosis - 1)/4 -+ 0.25 skewness     (minus for the upper half, plus for the lower).

Every look of every cell the run read is decided again from its stored moments with the study's own
decision code, first as stored and then with the half-width times sqrt(v) for v = 1.03125 (normal
errors), the cell's own v, and the larger of the two. The run's stopping looks bound what can be read:
a cell the correction leaves open where its configuration stopped is reported.
"""

import argparse
import math
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import pandas as pd

VARIANTS = ("stored", "normal", "own", "larger")


def own_v(row):
    n = float(row["np"])
    if n < 2:
        return 1.03125, 1.03125
    a, b, c, d = (float(row[f"pe{k}"]) / n for k in range(1, 5))
    m2 = b - a**2
    if not m2 > 0:
        return 1.03125, 1.03125
    skew = (c - 3 * a * b + 2 * a**3) / m2**1.5
    kurt = (d - 4 * a * c + 6 * a**2 * b - 3 * a**4) / m2**2
    base = 1 + 0.0625 * (kurt - 1) / 4
    return base + 0.25 * skew, base - 0.25 * skew


def corrected(variant):
    from tests.studies import few_cluster_sequential as seq

    plain = seq.bias_bounds.__wrapped__ if hasattr(seq.bias_bounds, "__wrapped__") else seq.bias_bounds

    def bounds(row, z, *, scale=None):
        out = []
        for half, v in zip(plain(row, z, scale=scale), own_v(row), strict=True):
            v = {"stored": 1.0, "normal": 1.03125, "own": v, "larger": max(v, 1.03125)}[variant]
            r = math.sqrt(max(v, 0.0))
            out.append(seq.Bound(half.point, half.point + r * (half.toward_pass - half.point),
                                 half.point + r * (half.toward_fail - half.point)))
        return tuple(out)

    bounds.__wrapped__ = plain
    return bounds


def one(task):
    study, run, gates_path, label = task
    from tests.studies import few_cluster_longitudinal_designs as designs
    from tests.studies import few_cluster_longitudinal_looks as looks
    from tests.studies import few_cluster_longitudinal_msm as msm
    from tests.studies import few_cluster_moments as fm
    from tests.studies import few_cluster_sequential as seq

    spec = {"s-l2": designs.S_L2, "s-l3": msm.S_L3}[study]
    global GATES
    if "GATES" not in globals():
        GATES = looks.gates_of(pd.read_csv(gates_path), spec)
    files = looks.key_files(Path(run) / label)
    if files.looks.empty:
        return []
    head, sizes, j = label.rsplit("__", 2)
    stored = files.looks.set_index(["cell", "look"])
    tables = {
        look: fm.combine([files.moments.loc[files.moments["block"] <= i + 1]], blocks=False)
        .set_index("cell").to_dict("index")
        for i, look in enumerate(seq.LOOKS) if look in set(files.looks["look"])
    }
    ran = files.timing.set_index("fit")["replicates"].to_dict()
    whole = files.lost["estimand"].fillna("") == ""
    rows = []
    for (cell, fit), _ in files.looks.groupby(["cell", "fit"]):
        mine = files.lost["fit"] == fit
        named = files.lost["estimand"].map(
            lambda e, f=fit: bool(e) and looks.stem_of(f, head, e, sizes, int(j[1:])) == cell)
        record = {"cell": cell, "key": label}
        for variant in VARIANTS:
            seq.bias_bounds = corrected(variant)
            verdict, at = "open", ran[fit]
            for look in [n for n in seq.LOOKS if n <= ran[fit]]:
                lost = int((mine & (whole | named) & (files.lost["replicate"] < look)).sum())
                said = seq.decide(tables[look].get(cell) or looks.empty_row(), look=look, lost=lost,
                                  licensed=GATES(cell).licensed, heavy=GATES(cell).heavy).decision
                if variant == "stored" and (cell, look) in stored.index:
                    assert said == stored.loc[(cell, look), "decision"], (cell, look, said)
                if said != seq.OPEN:
                    verdict, at = said, look
                    break
            record[variant], record[f"{variant}_look"] = verdict, at
        rows.append(record)
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("study", choices=["s-l2", "s-l3"])
    parser.add_argument("run", type=Path)
    parser.add_argument("gates", type=Path)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--first", type=int, default=None, help="only the first keys, for a trial")
    args = parser.parse_args()
    labels = sorted(p.parent.name for p in args.run.glob("*/done"))[: args.first]
    tasks = [(args.study, str(args.run), str(args.gates), k) for k in labels]
    with ProcessPoolExecutor(args.jobs) as pool:
        frame = pd.DataFrame([r for rows in pool.map(one, tasks, chunksize=4) for r in rows])
    print(len(labels), "keys,", len(frame), "cells read,", dict(Counter(frame["stored"])))
    for variant in VARIANTS[1:]:
        short = (frame[variant] == "open") & (frame["stored"] != "open")
        verdict = (frame[variant] != frame["stored"]) & ~short
        look = ~verdict & ~short & (frame[f"{variant}_look"] != frame["stored_look"])
        print(f"{variant}: {verdict.sum()} verdicts change, {look.sum()} deciding looks change, "
              f"{short.sum()} cells would need a later look than their fit reached")
        if (verdict | (short if variant == "own" else False)).any():
            print(frame.loc[verdict | (short if variant == "own" else False)].to_string())


if __name__ == "__main__":
    main()

"""Refit the IPSI and SDR worker share ``(F, w, m, c)`` of the longitudinal memory guard (X157-F7).

The guard's worker term is ``(m - 1) d + min(j, F) w d + c + j WORKER + HELPER``, so the
unmargined footprint of a parallel cold run is ``U = (m + min(j, F) w) d + c + j WORKER + HELPER
+ band``.  ``w`` and ``m`` are multiples of the predicted draw ``d`` (``draw_bytes``); ``c`` is a
fixed per-call term in bytes, which a pure per-draw share absorbs at small n and then inflates at
large n (cause 6).

Rows: every parallel (j >= 2) run of the X157 run 2 records (``records.jsonl``: G is the adjusted
footprint, P the PSS rise) and the archived cold rows of X106 J2d rev 9 (``archived/``, G only,
with ``d`` recomputed by the current ``draw_bytes`` in ``archived/draw.json``).  An archived row is
superseded when run 2 measured its family, fold count and n again: the archived rows ran on
pre-X137 code, and at the one re-measured shape (IPSI T8, F 10, 100k, j 4) current code uses about
35% less.

Per family and fold count of the grid {3, 5, 10, 20}, a two-stage linear program:
  safety     M U >= max(FLOOR G, P, G) on every row of that fold count;
  stage 1    minimise the largest M U / G over the rows;
  stage 2    at that largest ratio, minimise the sum of M U / G;
with m >= 1 and w, c >= 0.  w and m are then rounded up to three decimals and c up to a whole MiB,
which keeps every constraint.  Rows at fold counts off the grid (SDR 7) are checked through
``share()``'s interpolation, not fitted.

Usage: ``python fitshare.py [records.jsonl]``; prints the fit and every row's ratio, and the JSON
points to stdout's last line.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
WORKER = 251658240
HELPER = 67108864
MARGIN = 1.35
FLOOR = 1.29  # the lowest documented parallel ratio
GRID = (3, 5, 10, 20)
MIB = 2**20
GIB = 2**30
FAMILIES = ("ipsi", "sdr")


def rows(records: Path) -> list[dict]:
    """Every parallel row, new and (not superseded) archived."""
    out = []
    for line in records.read_text().splitlines():
        r = json.loads(line)
        p = r["prediction"]
        if r["status"] != "ok" or p["jobs"] < 2 or p["family"] not in FAMILIES:
            continue
        out.append(
            dict(
                family=p["family"], folds=p["folds"], n=r["cell"]["n"], jobs=p["jobs"],
                draw=p["draw"], band=p["band"], G=r["adjusted"], P=r["pss_rise_peak"],
                source="run2", label=json.dumps(r["cell"].get("case", "audit"), sort_keys=True),
            )
        )
    measured = {(r["family"], r["folds"], r["n"]) for r in out}
    draws = json.loads((HERE / "archived" / "draw.json").read_text())
    for path in sorted((HERE / "archived").glob("coldworkers*.jsonl")):
        for line in path.read_text().splitlines():
            r = json.loads(line)
            case = json.loads(r["case"])
            if (
                r["status"] != "ok" or r["n_jobs"] < 2 or case.get("boot")
                or case["est"] not in FAMILIES
                or (case["est"], case["folds"], r["n"]) in measured
            ):
                continue
            out.append(
                dict(
                    family=case["est"], folds=case["folds"], n=r["n"], jobs=r["n_jobs"],
                    draw=draws[f"{r['case']}|{r['n']}"], band=0.0, G=r["adjusted"], P=0,
                    source="J2d-rev9", label=r["case"],
                )
            )
    return out


def unmargined(point: tuple[float, float, float], row: dict) -> float:
    w, m, c = point
    k = min(row["jobs"], row["folds"])
    return (m + k * w) * row["draw"] + c + row["jobs"] * WORKER + HELPER + row["band"]


def fit(group: list[dict], folds: int) -> tuple[float, float, float]:
    """``(w, m, c)`` at one fold count, rounded up."""
    # Every row is divided by its G and c is in GiB, so the program is well scaled.
    a_safe, b_safe, a_ratio, b_ratio = [], [], [], []
    for r in group:
        k = min(r["jobs"], folds)
        coef = np.array([k * r["draw"], r["draw"], GIB]) / r["G"]
        fixed = (r["jobs"] * WORKER + HELPER + r["band"]) / r["G"]
        a_safe.append(np.r_[-coef, 0.0])
        b_safe.append(fixed - max(FLOOR * r["G"], r["P"], r["G"]) / MARGIN / r["G"])
        a_ratio.append(np.r_[MARGIN * coef, -1.0])
        b_ratio.append(-MARGIN * fixed)
    a, b = np.array(a_safe + a_ratio), np.array(b_safe + b_ratio)
    bounds = [(0, None), (1.0, None), (0, None), (0, None)]
    first = linprog([0, 0, 0, 1], A_ub=a, b_ub=b, bounds=bounds)
    assert first.status == 0, first.message
    print(f"# {folds} stage 1 largest ratio {first.x[3]:.3f}", file=sys.stderr)
    bounds[3] = (0, first.x[3] * (1 + 1e-9))
    second = linprog([0, 0, 1, 0], A_ub=a, b_ub=b, bounds=bounds)
    assert second.status == 0, second.message
    w, m, c, _ = second.x
    c *= GIB
    return (math.ceil(w * 1000 - 1e-9) / 1000, math.ceil(m * 1000 - 1e-9) / 1000,
            math.ceil(c / MIB - 1e-9) * MIB)


def share(points: list[tuple[int, float, float, int]], folds: int) -> tuple[float, float, float]:
    """``share()`` of the guard, with ``c``."""
    measured = [p[0] for p in points]
    if len(points) > 1 and folds > measured[-1]:
        (f0, *a), (f1, *b) = points[-2], points[-1]
        step = (folds - f1) / (f1 - f0)
        return tuple(
            max(max(p[i + 1] for p in points), b[i] + (b[i] - a[i]) * step) for i in range(3)
        )
    return tuple(float(np.interp(folds, measured, [p[i] for p in points])) for i in (1, 2, 3))


def main(records: Path) -> dict[str, list[list[float]]]:
    every = rows(records)
    points: dict[str, list] = {}
    for family in FAMILIES:
        points[family] = []
        for folds in GRID:
            group = [r for r in every if r["family"] == family and r["folds"] == folds]
            if group:
                points[family].append([folds, *fit(group, folds)])
    print("family folds  w     m     c (MiB)")
    for family, pts in points.items():
        for f, w, m, c in pts:
            print(f"{family:5} {f:5} {w:6.3f} {m:6.3f} {c // MIB:6d}")
    print("\nfamily F  source    n       j  predict/G  predict/P  label")
    low = math.inf
    for r in sorted(every, key=lambda r: (r["family"], r["folds"], r["source"], r["n"], r["jobs"])):
        predicted = MARGIN * unmargined(share(points[r["family"]], r["folds"]), r)
        ratio = predicted / r["G"]
        low = min(low, ratio)
        assert predicted >= r["P"] and ratio >= FLOOR - 1e-9, (r, ratio)
        p = f"{predicted / r['P']:9.2f}" if r["P"] else "        -"
        print(f"{r['family']:5} {r['folds']:2} {r['source']:9} {r['n']:6} {r['jobs']}"
              f"  {ratio:9.3f}  {p}  {r['label']}")
    print(f"\nlowest predict/G {low:.3f}")
    print(json.dumps(points))
    return points


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / "records" / "records.jsonl")

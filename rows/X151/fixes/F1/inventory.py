"""X151-F1 inventory (plan rev 6, section 9): what the switch to the effective count moves.

Run from the cleverly-tmle checkout on the implementation branch, with its package installed:

    cd /home/user/cleverly-tmle
    OMP_NUM_THREADS=1 python /home/user/cleverly-beta-plans/rows/X151/fixes/F1/inventory.py \
        --draws 200 --out /home/user/cleverly-beta-plans/rows/X151/fixes/F1/inventory.md

For every registered StudyRecord and every scenario it declares, the script draws the scenario's
sample with the study's own runner (``draw_scenario(scenario, n, replicate)``, replicates
``0..draws-1``; no fit) and reads the design the library's clustered rule reads:

- the cluster column (``cluster``, ``id``, ``cl``, ``site``, ``psu``: the first that holds fewer
  distinct values than rows; none means an unclustered scenario, which the switch cannot move),
  the weight column (``w``, ``wt``, ``weight``, ``weights``) and the binary point treatment
  (``A``, ``a``), whose arms the label count reads;
- ``J`` (positive-mass clusters), ``K`` (``effective_clusters`` with the arms), ``I`` and the
  expected ratio of V3 to V0 under independent rows whose variance is proportional to ``w^2``
  (``I^2 / (J/(J-1) (1 - 2 sum s t + sum s^2))``, plan (E1), (E5));
- whether ``floor(K + 0.5)`` and ``J`` fall on different sides of any floor (4, 6, 8, 9, 10, 15,
  20) or of 40, or ``I`` exceeds 1.07 (the label or the dependence tier can move); whether
  ``K < J`` below 40 (the df moves); whether ``J >= 40 > floor(K + 0.5)`` (the fit loses
  ``simultaneous_bands()``);
- for a scenario with PSU replicate weights (a ``psu`` column, or the study's slug naming
  ``replicate``), whether ``concentrated_psu_plugin`` fires at the default point floor (all
  rows, the ATE's curve), and at the longitudinal floor 20.

A StudyRecord names one anchor scenario; most clustered evidence lives in its property cells,
named ``<family>__<law>__j<J>__<variant>``. Those are not drawn here: the script lists, per study,
the property-cell laws that are not equal-size (``equal*`` laws keep ``K = J`` and V3 = V0 under
row-level treatment), because on those laws the variance (V3) and the df (``K < J``) move, and
the label moves wherever ``floor(K + 0.5)`` crosses the family floor. The anchor scenarios of the
same laws (``*_unequal_informative_*``, ``*_unequal_share_*``) are drawn above and give the size
of the move. Cluster-level-treatment laws (``ct*``) at equal sizes can move through the arm count.

An implementation-validation grid key's ``_dependence`` tier (``_support._dependence``) moves
exactly when ``floor(K + 0.5)`` and ``J`` fall on different sides of its floor or of 40, which is
the ``cross`` column of its study's row.

The df row is design-only: ``Kdf`` below ``K`` needs the fit's curve, which a draw without a fit
does not have; a study whose ``K`` equals ``J`` can still move its df where its curve is
correlated within unequal clusters, and only an equal-mass study cannot (plan (E6)).
"""

from __future__ import annotations

import argparse
import math
import sys
import time
import traceback
from pathlib import Path

import numpy as np

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT))

FLOORS = (4, 6, 8, 9, 10, 15, 20, 40)
CLUSTER_COLUMNS = ("cluster", "id", "cl", "site", "psu")
WEIGHT_COLUMNS = ("w", "wt", "weight", "weights")
TREATMENT_COLUMNS = ("A", "a")


def _column(frame, names):
    for name in names:
        if name in frame.columns:
            return name
    return None


def _frame(draw):
    frame = draw[0] if isinstance(draw, tuple) else draw
    if hasattr(frame, "to_pandas"):
        frame = frame.to_pandas()
    return frame


def design_of(frame, scenario=""):
    """(cluster codes, weights, arms) or None for an unclustered frame.

    A ``*cluster_average*`` scenario fits with weights one over the cluster size (its fit
    configuration, not a column), read here from its ``size`` column.
    """
    n = len(frame)
    cluster = None
    for name in CLUSTER_COLUMNS:
        if name in frame.columns:
            values = frame[name].to_numpy()
            if 1 < len(np.unique(values[~_isnan(values)])) < n:
                cluster = name
                break
    if cluster is None:
        return None
    values = frame[cluster].to_numpy()
    keep = ~_isnan(values)
    _, codes = np.unique(values[keep], return_inverse=True)
    wname = _column(frame, WEIGHT_COLUMNS)
    w = np.ones(n) if wname is None else np.asarray(frame[wname], dtype=float)
    if wname is None and "cluster_average" in scenario and "size" in frame.columns:
        w = 1.0 / np.asarray(frame["size"], dtype=float)
    aname = _column(frame, TREATMENT_COLUMNS)
    arms = None
    if aname is not None:
        a = np.asarray(frame[aname], dtype=float)
        levels = np.unique(a[np.isfinite(a)])
        if 2 <= levels.size <= 3:
            arms = [a[keep] == level for level in levels]
    return codes.astype(np.int64), w[keep], arms, cluster


def _isnan(values):
    try:
        return np.isnan(values.astype(float))
    except (TypeError, ValueError):
        return np.zeros(values.shape, bool)


def read(codes, w, arms):
    from cleverly.inference.cluster import effective_clusters

    e = effective_clusters(codes, weights=w, arms=arms)
    J = e.count
    keep = w > 0
    mass = np.bincount(codes[keep], w[keep], minlength=int(codes.max()) + 1)
    sq = np.bincount(codes[keep], w[keep] ** 2, minlength=int(codes.max()) + 1)
    pos = mass > 0
    s = mass[pos] / mass[pos].sum()
    t = sq[pos] / sq[pos].sum()
    c1 = 1 - 2 * np.sum(s * t) + np.sum(s * s)
    ratio = e.inflation**2 / (J / (J - 1) * c1) if J > 1 and math.isfinite(e.inflation) else math.nan
    return J, e.effective, e.inflation, ratio


def concentrated(codes, w):
    from cleverly.inference.cluster import effective_clusters, unequal_positive_cluster_mass

    if unequal_positive_cluster_mass(codes, w, w) is None:
        return False, False
    k = effective_clusters(codes, weights=w).rounded
    return k < 10, k < 20


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draws", type=int, default=200)
    parser.add_argument("--budget", type=float, default=60.0, help="seconds per scenario")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--only", default=None)
    args = parser.parse_args()

    from tests.studies.evidence.registry import registered

    rows = []
    errors = []
    for record in registered():
        if args.only and args.only not in record.slug:
            continue
        try:
            runner = record.runner()
        except Exception as error:  # noqa: BLE001
            errors.append((record.slug, "*", f"runner: {error!r}"))
            continue
        draw = getattr(runner, "draw_scenario", None)
        if draw is None:
            errors.append((record.slug, "*", "no draw_scenario"))
            continue
        for scenario in record.scenarios:
            n = record.n_of(scenario) if hasattr(record, "n_of") else record.n
            reads = []
            start = time.time()
            clustered = None
            psu = None
            try:
                for rep in range(args.draws):
                    frame = _frame(draw(scenario, n, rep))
                    design = design_of(frame, scenario)
                    if design is None:
                        clustered = False
                        break
                    clustered = True
                    codes, w, arms, cname = design
                    reads.append(read(codes, w, arms))
                    if cname == "psu" or "replicate" in record.slug:
                        psu = concentrated(codes, w)
                    if time.time() - start > args.budget:
                        break
            except Exception as error:  # noqa: BLE001
                errors.append((record.slug, scenario, repr(error)[:160]))
                if not reads:
                    continue
            if not clustered or not reads:
                continue
            arr = np.array(reads, float)
            J, K, I, ratio = arr.T
            rK = np.floor(K + 0.5)
            cross = [
                f for f in FLOORS if np.any((J >= f) != (rK >= f))
            ]
            rows.append(
                {
                    "study": record.slug,
                    "scenario": scenario,
                    "draws": len(reads),
                    "J": (J.min(), J.max()),
                    "K": (np.quantile(K, 0.05), np.median(K), np.quantile(K, 0.95)),
                    "I": (np.median(I), I.max()),
                    "ratio": np.nanmedian(ratio),
                    "cross": cross,
                    "condition": float(np.mean(I > 1.07)),
                    "df_moves": bool(np.any((K < J - 1e-9) & (rK < 40))),
                    "bands_lost": float(np.mean((J >= 40) & (rK < 40))),
                    "psu": psu,
                    "variance_moves": bool(abs(np.nanmedian(ratio) - 1.0) > 5e-4),
                }
            )
            print(record.slug, scenario, len(reads), file=sys.stderr, flush=True)
    cells = property_laws(registered(), args.only)
    write(args.out, rows, errors, args.draws, cells)


def property_laws(records, only):
    """{study: {law: number of property cells}} for clustered property cells on unequal laws."""
    import re

    out = {}
    for record in records:
        if only and only not in record.slug:
            continue
        names = [c for cs in (record.property_cells or {}).values() for c in cs]
        for name in names:
            match = re.match(r"^[^_].*?__(?P<law>[a-z0-9_+.]+?)__j(?P<j>\d+)__", name)
            if match is None:
                continue
            law = match.group("law")
            if law.startswith("equal"):
                continue
            out.setdefault(record.slug, {}).setdefault(law, 0)
            out[record.slug][law] += 1
    return out


def fmt(x, d=1):
    return "nan" if not np.isfinite(x) else f"{x:.{d}f}"


def write(path, rows, errors, draws, cells):
    moving = [
        r for r in rows if r["cross"] or r["condition"] > 0 or r["df_moves"] or r["variance_moves"]
    ]
    lines = [
        "# X151-F1 inventory (plan rev 6, section 9)",
        "",
        f"Written by `inventory.py` with `--draws {draws}` on the implementation branch. A row per "
        "clustered scenario of every registered StudyRecord; columns as the script's docstring "
        "defines them. `K` is design-only (the label count); `ratio` is E[V3]/E[V0] under "
        "independent rows. `cross` lists the floors (and 40) that `J` and `floor(K + 0.5)` fall on "
        "different sides of in some draw; `cond` is the share of draws with I > 1.07; `df` marks "
        "K < J below 40; `bands` is the share of draws that keep 40 clusters but lose "
        "`simultaneous_bands()`; `psu` is (fires at floor 10, fires at floor 20) for a replicate "
        "scenario.",
        "",
        f"Clustered scenarios read: {len(rows)}; scenarios whose label, tier, condition or df can "
        f"move: {len(moving)}; studies among them: {len({r['study'] for r in moving})}.",
        "",
        "## Studies to regenerate (K, df, label, condition or variance moves)",
        "",
        "From the anchor scenarios drawn here (`var` marks a variance-only move, E[V3]/E[V0] off 1 "
        "by more than 5e-4):",
        "",
    ]
    for study in sorted({r["study"] for r in moving}):
        names = [
            r["scenario"] + ("" if (r["cross"] or r["df_moves"] or r["condition"]) else " (var)")
            for r in moving
            if r["study"] == study
        ]
        lines.append(f"- `{study}`: {', '.join(names)}")
    lines += [
        "",
        "From the property cells on laws that are not equal-size (not drawn; see the docstring):",
        "",
    ]
    for study in sorted(cells):
        laws = ", ".join(f"{law} ({n} cells)" for law, n in sorted(cells[study].items()))
        lines.append(f"- `{study}`: {laws}")
    lines += [
        "",
        "## Every clustered scenario",
        "",
        "| study | scenario | draws | J | K (5%, 50%, 95%) | I (median, max) | ratio | cross | cond | df | bands | psu |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        j = r["J"]
        k = r["K"]
        lines.append(
            f"| `{r['study']}` | {r['scenario']} | {r['draws']} | "
            f"{int(j[0])}{'' if j[0] == j[1] else '-' + str(int(j[1]))} | "
            f"{fmt(k[0])}, {fmt(k[1])}, {fmt(k[2])} | {fmt(r['I'][0], 3)}, {fmt(r['I'][1], 3)} | "
            f"{fmt(r['ratio'], 3)} | {','.join(map(str, r['cross'])) or '-'} | "
            f"{fmt(r['condition'], 2)} | {'yes' if r['df_moves'] else '-'} | "
            f"{fmt(r['bands_lost'], 2)} | {r['psu'] if r['psu'] is not None else '-'} |"
        )
    if errors:
        lines += ["", "## Scenarios the script could not draw", ""]
        lines += [f"- `{s}` {sc}: {e}" for s, sc, e in errors]
    path.write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        raise

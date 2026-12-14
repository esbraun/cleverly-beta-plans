"""Rev 5.1, major 5: which committed studies the leverage correction moves, and their cost.

Reads cleverly-tmle `tests/canonical/` read-only (at a8e33bfe). Fits nothing.

Scope. A directory is moved when its replicates hold a point-treatment estimand whose interval
carries an inverse-propensity arm (EY1, EY0, EY[a], ATE and contrasts, ATT, ATC, RR, OR, PAR, PAF,
their strata, and the prefixed variants such as `case_control: ate`), fitted by an estimator that
exposes `g_n` (6b.7 item 3). `riesz_*` fits have no `g_n`: their intervals do not move (label
only) and they are listed apart. Regimen, survival, shift, dose, mediation, MSM, CATE-projection,
learned-rule and bound estimands do not move (6b.7 item 5). A "mixed" directory holds both: its
moved rows force a rerun of the declared run, so its whole recorded cost is counted (upper end).

Cost. A directory's cost is its recorded declared run in `run.log` (`wall seconds` x min(--jobs,
cores)); for `few_cluster_point_estimands` the separate property record (`property-timing.csv`) is
added. A directory without a timed Python run gets an estimate: its distinct (scenario, replicate)
units in `replicates.parquet` times the median core-seconds per unit of the timed moved
directories, with the interquartile range as the stated range. JSON `run.log` files that record
only an R comparator's wall time are not a Python run and are ignored.

F1 overlap. The F1 Part 2 regeneration (`fixes/F1/runner-brief.md`, "Part 2 runner
assignments") reruns some of these directories at the F1 commit; each would rerun again after F5.
"""

from __future__ import annotations

import glob
import json
import os
import re

import numpy as np
import pandas as pd

ROOT = "/home/user/cleverly-tmle/tests/canonical"
OUT = os.path.join(os.path.dirname(__file__), "out", "r51_regen.txt")

POINT = re.compile(
    r"^(?:[\w ]+: )?"
    r"(?:ey[01]|ate|att|atc|rr|or|par|paf|psi|psi_2|rr_t5"
    r"|ey\[[^\]]*\](?:\[[^\]]*\])?"
    r"|(?:ate|att|atc|rr|or|par|paf)\[[^\]]*\](?:\[[^\]]*\])?"
    r"|(?:ey[01]|ate|att|atc|rr|or)\[[A-Z]=[^\]]*\])"
    r"(?:__\w+)?$"
)
NEUTRAL = re.compile(r"^(?:[\w ]+: )?ey_obs$")
NO_GN = ("riesz_",)

# F1 Part 2 rows (runner-brief.md) by canonical directory, with their brief's core-hours.
F1 = {
    "ltmle_few_cluster": 12.0,
    "clustered_unequal_cvtmle": 1.3,
    "continuous_time_longitudinal": 16.0,
    "few_cluster_floor_stacked": 3.0,
    "few_cluster_floor_tmle": 61.0,
    "few_cluster_point_estimands": 0.1,
    "few_cluster_point_estimands (property)": 919.0,
    "learned_rule_stacked": 8.7,
    "replicate_weight_tmle": 53.0,
    "few_cluster_adaptive_learners": 376.0,
    "few_cluster_arm_means": 64.0,
    "few_cluster_arm_means_ltmle": 4.8,
    "few_cluster_crossfit_ltmle": 0.9,
    "few_cluster_floor_ltmle": 19.0,
    "case_control_known_prevalence": 0.7,
    "few-cluster-confirm (no directory)": 1.5,
}
F1_TOTAL = 1539.0
# Recorded elsewhere than run.log (whose only entry is a merge).
OVERRIDE = {"replicate_weight_tmle": (53.0, "F1 brief: 23,186 + 24,713 s wall at 4 jobs")}


def timed(d: str) -> float | None:
    log = os.path.join(ROOT, d, "run.log")
    if not os.path.exists(log):
        return None
    txt = open(log, errors="replace").read()
    best = None
    for b in re.split(r"(?m)^=== ", txt)[1:]:
        w = re.search(r"wall seconds:\s*([\d.]+)", b)
        if not w:
            continue
        cmd = re.search(r"command: (.*)", b)
        if cmd and "merge" in cmd.group(1):
            continue  # a merge of shards: not the run's cost
        j = re.search(r"--jobs[ ='\"]+(\d+)", b)
        c = re.search(r"cores:\s*(\d+)", b)
        ks = [int(x.group(1)) for x in (j, c) if x]
        cpu = float(w.group(1)) * (min(ks) if ks else 1) / 3600
        best = cpu if best is None else max(best, cpu)
    return best


def main() -> None:
    rows = []
    for p in sorted(glob.glob(ROOT + "/*/replicates.parquet")):
        d = p.split("/")[-2]
        df = pd.read_parquet(p, columns=["scenario", "estimand", "replicate"])
        ests = sorted(map(str, df.estimand.unique()))
        pt = [e for e in ests if POINT.match(e)]
        oth = [e for e in ests if not POINT.match(e) and not NEUTRAL.match(e)]
        if not pt:
            continue
        units = int(df[["scenario", "replicate"]].drop_duplicates().shape[0])
        cls = "point" if not oth else "mixed"
        if d.startswith(NO_GN):
            cls = "label-only"
        cpu = timed(d)
        if d == "few_cluster_point_estimands":
            pt_csv = pd.read_csv(os.path.join(ROOT, d, "property-timing.csv"))
            cpu = (cpu or 0.0) + pt_csv.cpu_seconds.sum() / 3600
        if d in OVERRIDE:
            cpu = OVERRIDE[d][0]
        rows.append(dict(dir=d, cls=cls, cpu=cpu, units=units, n_pt=len(pt), n_oth=len(oth)))
    t = pd.DataFrame(rows)
    moved = t[t.cls != "label-only"].copy()
    rate_src = moved[moved.cpu.notna() & ~moved.dir.isin(["few_cluster_point_estimands", *OVERRIDE])]
    rate = rate_src.cpu * 3600 / rate_src.units
    q25, q50, q75 = np.percentile(rate, [25, 50, 75])
    moved["est"] = moved.cpu
    miss = moved.cpu.isna()
    moved.loc[miss, "est"] = moved.loc[miss, "units"] * q50 / 3600
    lo = moved.est.where(~miss, moved.units * q25 / 3600).sum()
    hi = moved.est.where(~miss, moved.units * q75 / 3600).sum()

    L = []
    w = L.append
    w("r51_regen: committed studies the F5 leverage correction moves (cleverly-tmle a8e33bfe)")
    w(f"directories with replicates.parquet: {len(glob.glob(ROOT + '/*/replicates.parquet'))}; "
      f"of {len([x for x in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, x)) and x != '__pycache__'])} directories")
    w(f"moved: {len(moved)} ({(moved.cls == 'point').sum()} point-only, {(moved.cls == 'mixed').sum()} mixed); "
      f"label-only (no g_n): {', '.join(t[t.cls == 'label-only'].dir)}")
    w(f"timed rate source: {len(rate_src)} timed moved directories; core-seconds per (scenario, replicate) unit: "
      f"p25 {q25:.2f}, median {q50:.2f}, p75 {q75:.2f}")
    w("")
    w(f"{'directory':46} {'class':6} {'units':>7} {'core-h':>8} {'basis':9} F1")
    for r in moved.sort_values("est", ascending=False).itertuples():
        f1 = "F1" if r.dir in F1 else ""
        basis = "recorded" if not np.isnan(r.cpu if r.cpu is not None else np.nan) else "estimated"
        w(f"{r.dir:46} {r.cls:6} {r.units:7d} {r.est:8.1f} {basis:9} {f1}")
    rec = moved[~miss].est.sum()
    est = moved[miss].est.sum()
    w("")
    w(f"recorded: {(~miss).sum()} directories, {rec:.0f} core-h "
      f"(of which few_cluster_point_estimands property record {moved[moved.dir == 'few_cluster_point_estimands'].est.sum():.0f})")
    w(f"estimated: {miss.sum()} directories, {est:.0f} core-h (range {moved[miss].units.sum() * q25 / 3600:.0f}-"
      f"{moved[miss].units.sum() * q75 / 3600:.0f})")
    w(f"TOTAL moved: {rec + est:.0f} core-h (range {lo:.0f}-{hi:.0f}); point-only {moved[moved.cls == 'point'].est.sum():.0f}, "
      f"mixed {moved[moved.cls == 'mixed'].est.sum():.0f}")
    top = moved.sort_values("est", ascending=False).head(6)
    w("largest: " + ", ".join(f"{r.dir} {r.est:.0f}" for r in top.itertuples()))
    w("")
    ov = [d for d in F1 if d.split(" ")[0] in set(moved.dir) or d == "few-cluster-confirm (no directory)"]
    ov_cost = sum(F1[d] for d in ov)
    w("F1 Part 2 rows the F5 correction also moves (each reruns again after F5 if F1 regenerates first):")
    for d in ov:
        w(f"  {d:46} {F1[d]:7.1f} core-h (runner-brief)")
    w(f"  overlap total {ov_cost:.0f} of F1's {F1_TOTAL:.0f} core-h")
    w("F1 rows F5 does not move: " + ", ".join(d for d in F1 if d not in ov))
    w(f"Sequencing F5's code before F1's fold-in and regenerating once saves about {ov_cost:.0f} core-h; "
      f"F5's own regeneration then costs about {rec + est - ov_cost:.0f} core-h beyond the F1 runs.")
    w("")
    w("Overrides: " + "; ".join(f"{k} {v[0]} ({v[1]})" for k, v in OVERRIDE.items()))
    w("Conditional: adaptive_tmle_selective (370 core-h) moves only if AdaptiveTMLE exposes g_n "
      "(6b.7 item 3, classified at code time); otherwise it is label-only.")
    nop = sorted(x for x in os.listdir(ROOT) if os.path.isdir(os.path.join(ROOT, x))
                 and x != "__pycache__" and not os.path.exists(os.path.join(ROOT, x, "replicates.parquet")))
    w("Neutral (no IPW arm on treatment): ey_obs. Not counted (no replicates.parquet; fixtures, witnesses "
      "or comparator caches): " + ", ".join(nop))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

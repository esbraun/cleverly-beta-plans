"""Read the declared-size pilot (x58_declared.py) through the study's own summary.

    PYTHONPATH=<cleverly-tmle> python x58_declared_report.py [--out DIR]

Prints, per cell, the study's verdict row at the declared budget, then the study-wise pass
probability of the 12 gated calibration groups under the predictive model of the study module
("Sizes"), with each row centred on its declared-size pilot ratio.
"""

from __future__ import annotations

import argparse
import glob
import os

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

from tests.studies import ctmle_oat_per_arm_parametric_properties as props
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability
from tests.studies.evidence.schema import REPLICATE_COLUMNS

Z = float(norm.ppf(0.975))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="/home/claude/x58_declared_parts")
    args = parser.parse_args()
    frames = [pd.read_csv(path, keep_default_na=False) for path in sorted(glob.glob(os.path.join(args.out, "*.csv")))]
    raw = pd.concat(frames, ignore_index=True)
    failed = raw[raw["failure"].astype(str) != ""]
    print(f"rows {len(raw)}; failed replicates {len(failed)}")
    if len(failed):
        print(failed[["group", "replicate", "failure"]].head(20).to_string())
    ok = raw[raw["failure"].astype(str) == ""].copy()
    for column in ok.columns:
        if column not in ("property", "cell", "role", "group", "failure"):
            ok[column] = pd.to_numeric(ok[column], errors="coerce")
    groups = {name: frame for name, frame in ok.groupby("group")}
    complete = [g for g, frame in groups.items() if frame["replicate"].nunique() == props.GROUPS[g].replicates]
    print("complete groups:", complete)
    print("seconds per replicate:", {g: round(float(f.drop_duplicates("replicate")["seconds"].mean()), 3) for g, f in groups.items()})

    rows = []
    for (cell, role), frame in ok.groupby(["cell", "role"]):
        est, se, truth = frame["estimate"].to_numpy(), frame["std_error"].to_numpy(), frame["truth"].to_numpy()
        sd = float(np.std(est, ddof=1))
        ratio = float(np.mean(se) / sd)
        half = 2.576 * ratio * np.sqrt(1.0 / (2 * (len(est) - 1)) + (np.std(se, ddof=1) / np.mean(se)) ** 2 / len(est))
        cover = float(np.mean(np.abs(est - truth) <= Z * se))
        extra = ""
        if "psi0_covered" in frame and frame["psi0_covered"].notna().any():
            extra = f" psi0-coverage {frame['psi0_covered'].mean():.3f}"
        if frame["clipped_share"].notna().any():
            extra += f" clipped {frame['clipped_share'].mean():.3f}"
        rows.append(dict(group=frame["group"].iloc[0], cell=cell, role=role, R=len(est), ratio=ratio, lo=ratio - half, hi=ratio + half, cover=cover,
                         bias=float((est.mean() - truth.mean()) / sd), noise=float(np.std(se, ddof=1) / np.mean(se)), extra=extra))
    table = pd.DataFrame(rows).sort_values("cell")
    pd.set_option("display.width", 200)
    print(table.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

    complete_rows = [g for g in complete if g not in ("sharp_null", "power")]
    if set(complete_rows) == set(props.GROUPS) - {"sharp_null", "power"}:
        try:
            assembled = props._assemble([groups[g].loc[:, [*REPLICATE_COLUMNS, *props.EXTRA_COLUMNS]] for g in complete])
            summary = props.summarize_properties(assembled)
            cols = [c for c in ("property", "cell", "passed", "verdict", "se_ratio", "coverage") if c in summary.columns]
            print(summary.loc[:, cols].to_string(index=False))
        except Exception as exc:  # the report still prints the predictive model
            print("study summary not available:", repr(exc))

    gated = table[(table["role"] == "positive") & ~table["group"].isin(["sharp_null", "power"])]
    values = gated["ratio"].to_numpy()
    sds = ((gated["hi"] - gated["lo"]) / (2 * 2.576)).to_numpy()
    k = values.size
    tau = float(np.sqrt(max(np.var(values, ddof=1) * (k - 1) / chi2.ppf(0.2, k - 1) - np.mean(sds**2), 0.0)))
    print(f"\npooled tau80 over {k} positive rows: {tau:.4f}")
    rng = np.random.default_rng(1)
    total = 1.0
    for group in sorted(set(gated["group"])):
        sub = gated[gated["group"] == group]
        budget = int(sub["R"].iloc[0])
        probs = []
        for _ in range(2000):
            p = 1.0
            for _, row in sub.iterrows():
                true = rng.normal(row["ratio"], np.sqrt((row["hi"] - row["lo"]) ** 2 / (2 * 2.576) ** 2 + tau**2))
                coverage = float(norm.cdf(Z * true - row["bias"]) - norm.cdf(-Z * true - row["bias"]))
                p *= calibration_pass_probability(budget, true_se_ratio=true, coverage=coverage, se_noise=row["noise"])
            probs.append(p)
        total *= float(np.mean(probs))
        print(f"{group:<22} R {budget:>6} pass probability {np.mean(probs):.4f}")
    print(f"study-wise pass probability {total:.3f}")


if __name__ == "__main__":
    main()

"""Read the X58b1 pilot (x58b1_declared.py) through the study's own summary.

    PYTHONPATH=<worktree>/src:<worktree> python x58b1_declared_report.py [--out DIR]

Prints the failed replicates, the seconds per replicate, each cell's pilot ratio and coverage,
the study's own verdict table when every group is complete, and the study-wise pass probability
at the declared budgets. The pass probability uses the plan's G = 10 units of X58b1 (plan 13.6, design
review M1): six calibration groups (the generated-design pair is one), one type I group, the
primary phase and two negative controls. The declared-size pilot does not read the primary phase;
its pass probability enters as ``PRIMARY_PHASE_PASS`` (see below). A calibration group's probability multiplies its positive rows and the two derived
controls of its ``ate`` row. Each row is centred on its pilot ratio with variance
``s^2 + tau_80^2``, ``tau_80`` pooled over the gated positive rows. Each unit must reach
``0.95 ** (1 / 10) = 0.99488``.
"""

from __future__ import annotations

import argparse
import glob
import os

import numpy as np
import pandas as pd
from scipy.stats import binom, chi2, norm

from tests.studies import canonical_ctmle_oat_per_arm_parametric_crossfit as runner
from tests.studies import ctmle_oat_per_arm_parametric_crossfit_properties as props
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability
from tests.studies.evidence.inference import clopper_pearson
from tests.studies.evidence.properties import REPLICATE_COLUMNS

Z = float(norm.ppf(0.975))
Z99 = float(norm.ppf(0.995))
UNITS = runner.UNIT_COUNT  # 10
#: Pass probability of the primary phase at PRIMARY_REPLICATES = 1,200: 20,000 bootstrap resamples
#: of the 15,200 ``crossfit_1500`` pilot replicates (same law, n, folds and estimands as the
#: primary fit) through the primary verdict rules, from the design review M1 (0.9915 at 800).
PRIMARY_PHASE_PASS = 0.99985
TARGET = 0.95 ** (1.0 / UNITS)
BAND = runner.STUDY.margins.calibration_se_ratio
DRAWS = 2000


def red_below(replicates: int, ratio: float, se_noise: float) -> float:
    """Probability that the 99% SE-ratio interval lies wholly below the band's lower edge."""
    spread = ratio * float(np.sqrt(1.0 / (2.0 * (replicates - 1)) + se_noise**2 / replicates))
    return float(norm.cdf((BAND[0] - Z99 * spread - ratio) / spread))


def _summary(frame: pd.DataFrame) -> dict[str, float]:
    est, se, truth = frame["estimate"].to_numpy(), frame["std_error"].to_numpy(), frame["truth"].to_numpy()
    sd = float(np.std(est, ddof=1))
    ratio = float(np.mean(se) / sd)
    noise = float(np.std(se, ddof=1) / np.mean(se))
    half = Z99 * ratio * np.sqrt(1.0 / (2 * (len(est) - 1)) + noise**2 / len(est))
    return dict(
        R=len(est), ratio=ratio, lo=ratio - half, hi=ratio + half, noise=noise, sd=sd,
        cover=float(np.mean(np.abs(est - truth) <= Z * se)),
        bias=float((est.mean() - truth.mean()) / sd),
        reject=float(np.mean(np.abs(est - truth) > Z * se)),
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="/home/claude/x58b1_declared_parts")
    args = parser.parse_args()
    paths = sorted(glob.glob(os.path.join(args.out, "*.csv")))
    raw = pd.concat([pd.read_csv(p, keep_default_na=False) for p in paths], ignore_index=True)
    failed = raw[raw["failure"].astype(str) != ""]
    print(f"rows {len(raw)}; failed replicates {len(failed)}")
    if len(failed):
        print(failed[["group", "replicate", "failure"]].head(20).to_string())
    ok = raw[raw["failure"].astype(str) == ""].copy()
    for column in ok.columns:
        if column not in ("property", "cell", "role", "group", "failure"):
            ok[column] = pd.to_numeric(ok[column], errors="coerce")
    groups = {name: frame for name, frame in ok.groupby("group")}
    print(
        "seconds per replicate:",
        {g: round(float(f.drop_duplicates("replicate")["seconds"].mean()), 3) for g, f in groups.items()},
    )
    complete = [
        g for g, f in groups.items() if f["replicate"].nunique() == int(f["requested_replicates"].iloc[0])
    ]

    table = {}
    for (cell, role), frame in ok.groupby(["cell", "role"]):
        table[cell] = dict(group=frame["group"].iloc[0], role=role, **_summary(frame))
    shown = pd.DataFrame(table).T
    pd.set_option("display.width", 220)
    print(shown.drop(columns=["noise", "sd"]).to_string(float_format=lambda v: f"{v:.4f}"))
    for cell in (c for c in runner.CELLS if c.report == "psi0"):
        frame = ok[ok["cell"] == cell.name]
        print(f"{cell.name}: coverage of psi_0 {frame['psi0_covered'].mean():.3f}")
    for cell in (c for c in runner.CELLS if c.report == "root_n"):
        frame = ok[ok["cell"] == cell.name]
        scale = np.sqrt(frame["n"].iloc[0])
        print(
            f"{cell.name}: sqrt(n) SD {scale * np.std(frame['estimate'], ddof=1):.4f} "
            f"against {runner.curve_sd()[cell.estimand]:.4f}"
        )

    if set(complete) == set(props.GROUPS):
        try:
            assembled = props._assemble([groups[g].loc[:, [*REPLICATE_COLUMNS, *props.EXTRA_COLUMNS]] for g in complete])
            summary = props.summarize_properties(assembled)
            keep = [c for c in summary.columns if c in ("property", "cell", "se_ratio", "coverage") or "verdict" in c]
            print(summary.loc[:, keep].to_string(index=False))
        except Exception as exc:  # the report still prints the predictive model
            print("study summary not available:", repr(exc))

    # ---- the predictive model: positive rows first, for the pooled tau
    positives = shown[(shown["role"] == "positive") & (shown["group"] != "crossfit_null")]
    values = positives["ratio"].astype(float).to_numpy()
    sds = ((positives["hi"] - positives["lo"]).astype(float) / (2 * Z99)).to_numpy()
    k = values.size
    tau = float(np.sqrt(max(np.var(values, ddof=1) * (k - 1) / chi2.ppf(0.2, k - 1) - np.mean(sds**2), 0.0)))
    print(f"\npooled tau80 over {k} positive rows: {tau:.4f}")
    rng = np.random.default_rng(1)
    bounds = runner.control_bounds()
    units: dict[str, float] = {}

    def spread_of(row: pd.Series) -> float:
        return float(np.sqrt(((row["hi"] - row["lo"]) / (2 * Z99)) ** 2 + tau**2))

    for name in ("crossfit_1500", "crossfit_500", "crossfit_8000", "crossfit_pseudo_true", "repeats", "crossfit_generated_design"):
        budget = runner.BUDGETS[name]
        sub = shown[(shown["group"] == name) & (shown["role"] == "positive")]
        probs = []
        for _ in range(DRAWS):
            p = 1.0
            for _, row in sub.iterrows():
                true = float(np.clip(rng.normal(row["ratio"], spread_of(row)), 0.3, 3.0))
                coverage = float(norm.cdf(Z * true - row["bias"]) - norm.cdf(-Z * true - row["bias"]))
                coverage = float(np.clip(coverage, 1e-6, 1.0 - 1e-6))
                p *= calibration_pass_probability(budget, true_se_ratio=true, coverage=coverage, se_noise=row["noise"])
            probs.append(p)
        unit = float(np.mean(probs))
        label = f"{name}__ate"
        if label in bounds and f"{label}__corrected" in shown.index:
            base = shown.loc[f"{label}__corrected"]
            scale = bounds[label] / np.sqrt(runner.CALIBRATION_N)
            noisy = float(base["ratio"]) / float(np.sqrt(1.0 + (scale / base["sd"]) ** 2))
            for kind, ratio in (
                ("shrunken_se_control", runner.SHRUNKEN_SE_FACTOR * float(base["ratio"])),
                ("noise_control", noisy),
            ):
                control = red_below(budget, ratio, float(base["noise"]))
                print(f"  {name} {kind}: ratio {ratio:.3f}, red probability {control:.6f}")
                unit *= control
        units[name] = unit

    for cell, side in runner.NEGATIVE_CONTROLS.items():
        row = shown.loc[cell]
        budget = runner.BUDGETS[row["group"]]
        probs = [
            red_below(
                budget,
                float(np.clip(rng.normal(row["ratio"], (row["hi"] - row["lo"]) / (2 * Z99)), 0.05, 5.0)),
                float(row["noise"]),
            )
            for _ in range(DRAWS)
        ]
        units[cell] = float(np.mean(probs))
        print(f"  negative control {cell}: ratio {row['ratio']:.4f} (declared side {side}), red probability {units[cell]:.6f}")

    # ---- the type I group, exact binomial
    margins = runner.STUDY.margins
    budget = runner.BUDGETS["crossfit_null"]
    ceiling = margins.alpha + margins.type_i_margin
    allowed = max(
        j for j in range(budget) if clopper_pearson(j, budget, confidence_level=margins.confidence_level).high <= ceiling
    )
    lost = int(0.01 * budget)
    rate = float(shown.loc["sharp_null", "reject"])
    for label, true_rate, margin_lost in (
        ("pilot rate", rate, 0),
        ("0.055", 0.055, 0),
        ("pilot rate, FAILURE_BOUND lost as rejections", rate, lost),
    ):
        print(f"  sharp_null at {label} {true_rate:.4f}: pass probability {binom.cdf(allowed - margin_lost, budget, true_rate):.6f} (at most {allowed - margin_lost} of {budget})")
    units["sharp_null"] = float(binom.cdf(allowed, budget, max(rate, 0.05)))

    units["primary_phase"] = PRIMARY_PHASE_PASS
    print(f"\nper-unit target {TARGET:.5f} (G = {UNITS})")
    for name, value in units.items():
        flag = "" if value >= TARGET else "  BELOW TARGET"
        print(f"{name:<62} pass probability {value:.5f}{flag}")
    print(f"units {len(units)}; study-wise pass probability {np.prod(list(units.values())):.3f}")


if __name__ == "__main__":
    main()

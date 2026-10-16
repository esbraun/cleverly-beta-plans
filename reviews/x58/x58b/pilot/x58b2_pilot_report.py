"""Read the X58b2 pilot (x58b2_pilot.py) through the study's own summary.

    PYTHONPATH=<worktree>/src:<worktree> python x58b2_pilot_report.py --out DIR [--mode budgets|declared]
                                                                       [--primary DIR]

``--mode budgets`` (step 2): prints failures, seconds per replicate, each cell's ratio and coverage,
``tau_80`` pooled over the study's positive calibration rows (the X58 arm-pooled predictive rule),
and for each group the smallest multiple of 400 whose pass probability reaches the per-unit target
``0.95 ** (1 / G)`` (G = 19).  A group's unit is its positive rows, its band cell and its two derived
controls.  ``--mode declared`` (step 4) evaluates the same model at the study's ``BUDGETS`` and
prints the study-wise pass probability with all 19 units.  ``--primary DIR`` reads the primary
phase in full and by a bootstrap of its replicates.

The model is X58b1's: each row's true SE ratio is ``N(pilot ratio, s^2 + tau_80^2)``, drawn per row;
a band cell uses the exact Clopper-Pearson pass probability of its joint coverage; a derived
control and a negative control use the probability that its interval leaves the band on its side.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
from dataclasses import replace

import numpy as np
import pandas as pd
from scipy.special import ndtr
from scipy.stats import beta, binom, chi2, norm

from tests.studies import canonical_ctmle_oat_per_arm_parametric_extensions as runner
from tests.studies import ctmle_oat_per_arm_parametric_extensions_properties as props
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability
from tests.studies.evidence.performance import independent_performance_tests
from tests.studies.evidence.properties import REPLICATE_COLUMNS
from tests.studies.evidence.schema import REPLICATE_COLUMNS as PRIMARY_COLUMNS

Z = float(norm.ppf(0.975))
Z99 = float(norm.ppf(0.995))
UNITS = runner.UNIT_COUNT
TARGET = 0.95 ** (1.0 / UNITS)
MARGINS = runner.STUDY.margins
BAND = MARGINS.calibration_se_ratio
COV_BAND = MARGINS.calibration_coverage
DRAWS = 20_000
CAP = 80_000


# ---------------------------------------------------------------- the vectorized pass rule


def cal_pass(r, true, coverage, noise):
    """``calibration_pass_probability`` on arrays (checked against the scalar rule in main)."""
    r = np.asarray(r, dtype=float)
    spread = true * np.sqrt(1.0 / (2.0 * (r - 1.0)) + noise**2 / r)
    ratio = ndtr((BAND[1] - Z99 * spread - true) / spread) - ndtr((BAND[0] + Z99 * spread - true) / spread)
    width = np.sqrt(coverage * (1.0 - coverage) / r)
    covered = ndtr((COV_BAND[1] - Z99 * width - coverage) / width) - ndtr((COV_BAND[0] + Z99 * width - coverage) / width)
    return np.maximum(ratio, 0.0) * np.maximum(covered, 0.0)


def red_below(r, ratio, noise):
    spread = ratio * np.sqrt(1.0 / (2.0 * (r - 1.0)) + noise**2 / r)
    return ndtr((BAND[0] - Z99 * spread - ratio) / spread)


def red_above(r, ratio, noise):
    spread = ratio * np.sqrt(1.0 / (2.0 * (r - 1.0)) + noise**2 / r)
    return 1.0 - ndtr((BAND[1] + Z99 * spread - ratio) / spread)


def cp(k, r, level=0.99):
    tail = (1.0 - level) / 2.0
    k = np.asarray(k, dtype=float)
    low = np.where(k > 0, beta.ppf(tail, np.maximum(k, 1), r - k + 1), 0.0)
    high = np.where(k < r, beta.ppf(1.0 - tail, k + 1, np.maximum(r - k, 1)), 1.0)
    return low, high


def band_pass(r, p):
    """Probability that the joint-coverage interval lies inside the coverage band."""
    k = np.arange(int(r * (COV_BAND[0] - 0.02)), int(r * (COV_BAND[1] + 0.02)) + 1)
    low, high = cp(k, r)
    inside = k[(low >= COV_BAND[0]) & (high <= COV_BAND[1])]
    if inside.size == 0:
        return np.zeros_like(p)
    return binom.cdf(inside.max(), r, p) - binom.cdf(inside.min() - 1, r, p)


def joint_red(r, p):
    """Probability that the upper end of the joint-coverage interval is below 0.95."""
    k = np.arange(int(r * 0.7), int(r * 0.95) + 1)
    _, high = cp(k, r)
    below = k[high < 0.95]
    return binom.cdf(below.max(), r, p) if below.size else np.zeros_like(p)


# ------------------------------------------------------------------------------ the data


def load(path: str) -> pd.DataFrame:
    paths = sorted(glob.glob(os.path.join(path, "*.csv")))
    raw = pd.concat([pd.read_csv(p, keep_default_na=False) for p in paths], ignore_index=True)
    return raw


def summary_of(frame: pd.DataFrame) -> dict[str, float]:
    est, se, truth = (frame[c].to_numpy(dtype=float) for c in ("estimate", "std_error", "truth"))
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


def joint_of(frame: pd.DataFrame) -> dict[str, float]:
    return dict(R=len(frame), cover=float(frame["covered"].astype(float).mean()))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--mode", choices=("budgets", "declared"), default="declared")
    parser.add_argument("--also", default="", help="a second parts directory, pooled with --out")
    parser.add_argument("--primary", default="")
    parser.add_argument("--json", default="")
    args = parser.parse_args()
    # the vectorized rule equals the scalar rule
    for r, t, c, n in ((4000, 1.01, 0.949, 0.02), (900, 0.97, 0.93, 0.03)):
        assert abs(float(cal_pass(r, t, c, n)) - calibration_pass_probability(r, true_se_ratio=t, coverage=c, se_noise=n)) < 1e-12
    raw = load(args.out)
    if args.also:
        extra = load(args.also)
        extra["replicate"] = pd.to_numeric(extra["replicate"], errors="coerce") + 1_000_000
        raw = pd.concat([raw, extra], ignore_index=True)
        print(f"pooled with {args.also}: independent seeds, replicates offset")
    failed = raw[raw["failure"].astype(str) != ""]
    print(f"rows {len(raw)}; failed replicates {len(failed)}")
    if len(failed):
        by = failed.groupby(["group", failed["failure"].astype(str).str.split(":").str[0]]).size()
        print("failures by group and fit:\n" + by.to_string())
        print(failed[["group", "replicate", "failure"]].head(10).to_string())
    ok = raw[raw["failure"].astype(str) == ""].copy()
    for column in ok.columns:
        if column not in ("property", "cell", "role", "group", "failure"):
            ok[column] = pd.to_numeric(ok[column], errors="coerce")
    groups = {name: frame for name, frame in ok.groupby("group")}
    done = {g: int(f["replicate"].nunique()) for g, f in groups.items()}
    lost = failed.groupby("group").size().to_dict()
    sec = {g: float(f.drop_duplicates("replicate")["seconds"].mean()) for g, f in groups.items()}
    print("replicates kept:", done, "\nlost:", lost)
    print("seconds per replicate:", {g: round(s, 3) for g, s in sec.items()})
    print("declared-run CPU-h at these times:", round(sum(sec[g] * runner.BUDGETS[g] for g in sec) / 3600 + 2 * runner.PRIMARY_REPLICATES * 0.05 / 3600, 2))

    table: dict[str, dict] = {}
    joint: dict[str, dict] = {}
    for (cell, role, prop), frame in ok.groupby(["cell", "role", "property"]):
        if prop == "simultaneous_coverage":
            joint[cell] = dict(group=frame["group"].iloc[0], role=role, **joint_of(frame))
        elif prop != "type_i_error":
            table[cell] = dict(group=frame["group"].iloc[0], role=role, prop=prop, **summary_of(frame))
    shown = pd.DataFrame(table).T
    pd.set_option("display.width", 220)
    print(shown.drop(columns=["noise", "sd", "prop"]).to_string(float_format=lambda v: f"{v:.4f}"))
    print("\njoint coverage (R, coverage):")
    for cell, row in joint.items():
        print(f"  {cell:<62} {row['role']:<9} R {row['R']:>6} joint coverage {row['cover']:.4f}")
    null = {}
    for cell, frame in ok[ok["property"] == "type_i_error"].groupby("cell"):
        null[cell] = float(frame["rejected"].astype(float).mean()) if frame["rejected"].notna().all() else float(np.mean(np.abs(frame["estimate"] - frame["truth"]) > Z * frame["std_error"]))
        print(f"  {cell}: rejection rate {null[cell]:.4f} over {len(frame)}")
    # shipped-curve control checks against the exact values
    for name, side in runner.NEGATIVE_CONTROLS.items():
        if name in shown.index:
            row = shown.loc[name]
            print(f"  control {name}: ratio {row['ratio']:.4f} [{row['lo']:.4f}, {row['hi']:.4f}] declared side {side}")

    # ------------------------------------------------------------------ the study's own summary
    complete = all(done.get(g, 0) + lost.get(g, 0) == int(ok[ok["group"] == g]["requested_replicates"].iloc[0]) for g in props.GROUPS if g in groups) and set(groups) >= set(props.GROUPS)
    if complete:
        try:
            frames = []
            for g in props.GROUPS:
                frame = groups[g].loc[:, [*REPLICATE_COLUMNS, *props.EXTRA_COLUMNS]].copy()
                frame["failed_replicates"] = lost.get(g, 0)
                frames.append(frame)
            assembled = props._assemble(frames)
            summary = props.summarize_properties(assembled)
            keep = [c for c in summary.columns if c in ("property", "cell", "se_ratio", "coverage", "passed", "property_passed") or c.startswith("joint")]
            print("\nstudy summary (the declared reading on the pilot rows):")
            print(summary.loc[:, keep].to_string(index=False))
            for col in ("passed",):
                if col in summary:
                    print("failing rows:", summary.loc[~summary[col].astype(bool), "cell"].tolist())
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print("study summary not available:", repr(exc))

    # ---------------------------------------------------------- the predictive model: tau_80
    positives = shown[(shown["role"] == "positive") & shown["prop"].isin(["interval_calibration", "generated_design"])]
    values = positives["ratio"].astype(float).to_numpy()
    sds = ((positives["hi"] - positives["lo"]).astype(float) / (2 * Z99)).to_numpy()
    k = values.size

    def tau_of(v, s):
        kk = v.size
        return float(np.sqrt(max(np.var(v, ddof=1) * (kk - 1) / chi2.ppf(0.2, kk - 1) - np.mean(s**2), 0.0)))

    tau = tau_of(values, sds)
    print(f"\npooled tau80 over {k} positive rows: {tau:.4f}")
    for g in props.GROUPS:
        sub = positives[positives["group"] == g]
        if len(sub) > 1:
            print(f"  group-only tau80 {g}: {tau_of(sub['ratio'].astype(float).to_numpy(), ((sub['hi'] - sub['lo']).astype(float) / (2 * Z99)).to_numpy()):.4f} over {len(sub)} rows")
    rng = np.random.default_rng(20261178)
    bounds = runner.control_bounds()
    positive_rows = shown[shown["role"] == "positive"]

    def unit(group: str, budget: int, tau_value: float, draws: int = DRAWS) -> tuple[float, dict[str, float]]:
        """The group's pass probability at ``budget`` and its parts."""
        rng = np.random.default_rng(20261178)  # common random numbers across budgets
        parts: dict[str, float] = {}
        sub = positives[positives["group"] == group]
        logp = np.zeros(draws)
        for cell, row in sub.iterrows():
            spread = float(np.sqrt(((row["hi"] - row["lo"]) / (2 * Z99)) ** 2 + tau_value**2))
            true = np.clip(rng.normal(row["ratio"], spread, draws), 0.3, 3.0)
            coverage = np.clip(ndtr(Z * true - row["bias"]) - ndtr(-Z * true - row["bias"]), 1e-6, 1 - 1e-6)
            logp += np.log(np.maximum(cal_pass(budget, true, coverage, float(row["noise"])), 1e-300))
        prob = np.exp(logp)
        for label in (l for l in runner.CONTROL_LABELS if l.split("__")[0] == group):
            base = shown.loc[f"{label}__corrected"]
            scale = bounds[label] / np.sqrt(runner.CALIBRATION_N)
            noisy = float(base["ratio"]) / float(np.sqrt(1.0 + (scale / base["sd"]) ** 2))
            for kind, ratio in (("shrunken", runner.SHRUNKEN_SE_FACTOR * float(base["ratio"])), ("noise", noisy)):
                red = float(red_below(budget, ratio, float(base["noise"])))
                parts[f"{label}:{kind}"] = red
                prob = prob * red
        for band in (b for b in runner.GROUPS[group].bands):
            row = joint[f"{band.label}__simultaneous_band"]
            p = np.clip(rng.normal(row["cover"], np.sqrt(row["cover"] * (1 - row["cover"]) / row["R"]), draws), 0.5, 0.999)
            bp = band_pass(budget, p)
            parts[f"{band.label}:band"] = float(bp.mean())
            prob = prob * bp
        return float(prob.mean()), parts

    units: dict[str, float] = {}
    if args.mode == "budgets":
        budgets: dict[str, int] = {}
        pooled_by_group = {}
        for g in (g for g in props.GROUPS if g != "three_arm_null"):
            for label, tau_value in (("study-pooled tau", tau),):
                chosen = None
                curve = []
                for budget in range(400, CAP + 1, 400):
                    value, parts = unit(g, budget, tau_value)
                    curve.append((budget, value))
                    if value >= TARGET and chosen is None:
                        chosen = (budget, value, parts)
                    if chosen and budget >= chosen[0] + 1200:
                        break
                budgets[g] = chosen[0] if chosen else -1
                near = [(b, round(v, 5)) for b, v in curve if chosen and chosen[0] - 800 <= b <= chosen[0] + 800]
                print(f"BUDGET {g:<28} {label}: {budgets[g]:>6}  pass {chosen[1] if chosen else float('nan'):.5f}  near {near}")
                if chosen:
                    low_parts = {k_: round(v, 5) for k_, v in chosen[2].items() if v < 0.9999}
                    print(f"      parts below 0.9999: {low_parts}")
        for g, chosen in budgets.items():
            if chosen < 0:
                curve = [(b_, unit(g, b_, tau)[0]) for b_ in list(range(400, 8001, 400)) + list(range(9200, CAP + 1, 2000)) + [CAP]]
                best = max(curve, key=lambda t: t[1])
                print(f"CURVE {g} (budget, pass): {[(b_, round(v, 4)) for b_, v in curve]}")
                print(f"BEST {g}: budget {best[0]} pass {best[1]:.5f}")
        # sensitivity: the group-only tau
        for g in (g for g in props.GROUPS if g not in ("three_arm_null",)):
            sub = positives[positives["group"] == g]
            tg = tau_of(sub["ratio"].astype(float).to_numpy(), ((sub["hi"] - sub["lo"]).astype(float) / (2 * Z99)).to_numpy()) if len(sub) > 1 else tau
            chosen = None
            for budget in range(400, CAP + 1, 400):
                value, _ = unit(g, budget, tg)
                if value >= TARGET:
                    chosen = budget
                    break
            print(f"SENSITIVITY group-only tau {g:<28} tau {tg:.4f} budget {chosen}")
        if args.json:
            with open(args.json, "w") as handle:
                json.dump({"tau80": tau, "budgets": budgets, "target": TARGET}, handle, indent=1)
    # ---------------------------------------------------------------- units at the declared budgets
    print(f"\nper-unit target {TARGET:.5f} (G = {UNITS})")
    tau_used = tau
    for g in (g for g in props.GROUPS if g != "three_arm_null"):
        value, parts = unit(g, runner.BUDGETS[g], tau_used)
        units[g] = value
        print(f"{g:<62} R {runner.BUDGETS[g]:>6} pass probability {value:.5f}{'' if value >= TARGET else '  BELOW TARGET'}")
        print(f"      parts below 0.9999: { {k_: round(v, 5) for k_, v in parts.items() if v < 0.9999} }")
    # negative controls
    for cell, side in runner.NEGATIVE_CONTROLS.items():
        budget = runner.BUDGETS[cell.split("__")[0] if cell.split("__")[0] in runner.BUDGETS else "three_arm"]
        if cell in joint:
            row = joint[cell]
            p = np.clip(rng.normal(row["cover"], np.sqrt(row["cover"] * (1 - row["cover"]) / row["R"]), DRAWS), 0.05, 0.999)
            value = float(joint_red(budget, p).mean())
            note = f"joint coverage {row['cover']:.4f}"
        else:
            row = shown.loc[cell]
            spread_ = (row["hi"] - row["lo"]) / (2 * Z99)
            ratio = np.clip(rng.normal(row["ratio"], spread_, DRAWS), 0.05, 5.0)
            fn = red_above if side == "above" else red_below
            value = float(fn(budget, ratio, float(row["noise"])).mean())
            note = f"ratio {row['ratio']:.4f}"
        units[cell] = value
        print(f"  negative control {cell}: R {budget}, {note} (side {side}), red probability {value:.6f}")
    # type I
    budget = runner.BUDGETS["three_arm_null"]
    ceiling = MARGINS.alpha + MARGINS.type_i_margin
    kk = np.arange(0, int(budget * 0.2))
    _, high = cp(kk, budget)
    allowed = int(kk[high <= ceiling].max())
    lost_null = int(runner.FAILURE_BOUND * budget)
    rates = list(null.values())
    for label, rate_list, shift in (
        ("pilot rates", rates, 0),
        ("0.055", [0.055, 0.055], 0),
        ("pilot rates, FAILURE_BOUND lost as rejections", rates, lost_null),
    ):
        value = float(np.prod([binom.cdf(allowed - shift, budget - shift, max(r, 0.0)) for r in rate_list]))
        print(f"  type I at {label} {[round(r, 4) for r in rate_list]}: pass probability {value:.6f} (at most {allowed - shift} of {budget - shift})")
    units["three_arm_null"] = float(np.prod([binom.cdf(allowed, budget, max(r, 0.05)) for r in rates]))
    # primary
    if args.primary:
        units["primary_phase"] = primary(args.primary)
    else:
        print("  (no --primary: the primary phase is left out of the product)")
    print(f"\nunits {len(units)} (G = {UNITS}); study-wise pass probability {np.prod(list(units.values())):.4f}")
    for name, value in units.items():
        print(f"  {name:<72} {value:.5f}{'' if value >= TARGET else '  BELOW TARGET'}")


def primary(path: str) -> float:
    """The primary phase read in full, then by a bootstrap of its replicates (jointly over estimands)."""
    raw = load(path)
    bad = raw[raw["failure"].astype(str) != ""]
    print(f"\nprimary phase: {len(raw)} rows, failed replicates {len(bad)}")
    ok = raw[raw["failure"].astype(str) == ""].drop(columns=["group", "seconds", "failure"])
    ok = ok.loc[:, list(PRIMARY_COLUMNS)]
    record = replace(runner.STUDY, margins=replace(MARGINS, bootstrap_replicates=1000))
    result = independent_performance_tests(ok, record=record, n_jobs=1)
    show = result[["scenario", "estimand", "replicates", "coverage", "coverage_ci_lower", "se_ratio", "se_ratio_ci_lower", "se_ratio_ci_upper", "standardized_bias", "bias_equivalent", "coverage_valid", "se_calibrated", "passed"]]
    print(show.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    full = bool(result["passed"].all())
    print(f"primary phase read in full at {runner.PRIMARY_REPLICATES} per law: all rows pass = {full}")
    # bootstrap of the replicates: resample replicate ids within a scenario, jointly over its estimands
    rng = np.random.default_rng(99)
    passes = []
    small = replace(MARGINS, bootstrap_replicates=200)
    record_small = replace(runner.STUDY, margins=small)
    keyed = {s: f for s, f in ok.groupby("scenario")}
    for _ in range(200):
        parts = []
        for scenario, frame in keyed.items():
            ids = np.sort(frame["replicate"].unique())
            draw = rng.choice(ids, size=ids.size, replace=True)
            by = {i: g for i, g in frame.groupby("replicate")}
            resampled = pd.concat([by[i].assign(replicate=j) for j, i in enumerate(draw)], ignore_index=True)
            parts.append(resampled)
        out = independent_performance_tests(pd.concat(parts, ignore_index=True), record=record_small, n_jobs=1)
        passes.append(bool(out["passed"].all()))
    value = float(np.mean(passes))
    print(f"primary phase bootstrap pass probability over 200 resamples: {value:.4f}")
    return value


if __name__ == "__main__":
    main()

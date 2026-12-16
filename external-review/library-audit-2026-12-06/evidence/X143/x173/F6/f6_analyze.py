"""X173-F6 analysis: the declared readouts of external-review/library-audit-2026-12-06/evidence/X143/x173/F6/plan.md section 5.

Usage: python -I f6_analyze.py OUTDIR
Reads OUTDIR/f6_<CELL>.jsonl (primary), f6_<CELL>_nested.jsonl and f6_<CELL>_spare.jsonl, prints
Markdown tables, writes OUTDIR/f6_summary.json. Every number the plan's decision rules read is here.
"""

import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from f6_level import CELLS, NESTED_CELLS, NESTED_SEEDS, log_ratio_and_var  # noqa: E402

BOOT_SEED = 175_990_001  # tested cells
INJECT_SEED = 175_990_002
A0_BOOT_SEED = 175_990_003  # A0 reference, independent of the tested cells' bootstrap
BOOT = 2000
Z95 = NormalDist().inv_cdf(0.975)
PRIMARY = tuple(c for c in CELLS if c != "A0_sim_gauss")
Z_PRIMARY = NormalDist().inv_cdf(1 - 0.025 / len(PRIMARY))  # Bonferroni over the primary cells
NEST_TESTED = tuple(c for c in NESTED_CELLS if c != "A0_sim_gauss")
Q_NESTED = 0.025 / (2 * len(NEST_TESTED))  # Bonferroni over 2 readouts x the tested nested cells
NOMINAL = 1 / 15
ANCHOR_BAND = (0.055, 0.080)  # A0 Wilson interval must meet this band (plan 4.1)
SIDES = ("bias", "se_ratio", "coverage")


def wilson(k, n, z):
    if n == 0:
        return (math.nan, math.nan)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def _load(path):
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()] if path.exists() else []


def _values(r):
    return [math.log(v) for v in r["values"]] if r.get("log_scale") else r["values"]


def _side(b):
    """Which band edge a failing reading's interval crosses (the upper one wins a tie)."""
    return "in" if b["inside"] else ("high" if b["hi"] > _band(b)[1] else "low")


def _band(b):
    return {"bias": (-0.20, 0.20), "se_ratio": (0.85, 1.15), "coverage": (0.88, 0.99)}[b["name"]]


def _branch(lo, hi):
    if lo > 0.10:
        return "broken"
    if hi <= 0.10:
        return "holds"
    return "inconclusive"


def primary(name, rows, z):
    errors = [r["error"] for r in rows if "error" in r]
    ok = [r for r in rows if "error" not in r]
    off = sum(r["rung"] != "L2" or r["passed"] is None for r in ok)
    n = len(ok)
    fails = sum(r["passed"] is False for r in ok)
    lo, hi = wilson(fails, n, z)
    out = {"cell": name, "runs": n, "errors": len(errors), "error_examples": errors[:3], "not_l2": off,
           "fail": fails, "rate": fails / n, "wilson": (lo, hi), "z": z, "branch": _branch(lo, hi)}
    for reading in SIDES:
        for side in ("low", "high"):
            out[f"fail_{reading}_{side}"] = sum(
                any(b["name"] == reading and _side(b) == side for b in r["readings"]) for r in ok)
    pairs = [log_ratio_and_var(_values(r), r["se"]) for r in ok]
    lr, wv = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
    half = z * lr.std(ddof=1) / math.sqrt(n)
    out.update(log_ratio_mean=float(lr.mean()), log_ratio_ci=(float(lr.mean() - half), float(lr.mean() + half)),
               log_ratio_halfwidth=float(half), var_total=float(lr.var(ddof=1)), var_delta=float(wv.mean()),
               z_var=float(np.var((lr - lr.mean()) / np.sqrt(wv), ddof=1)))
    # Offline interval reproduces the recorded se_ratio reading (plan 4.1, tolerance 1e-12).
    worst = 0.0
    for r, a, v in zip(ok, lr, wv):
        rec = next(b for b in r["readings"] if b["name"] == "se_ratio")
        mine = (math.exp(a), math.exp(a - Z95 * math.sqrt(v)), math.exp(a + Z95 * math.sqrt(v)))
        worst = max(worst, *(abs(x - y) for x, y in zip(mine, (rec["est"], rec["lo"], rec["hi"]))))
    out["max_abs_diff_recorded"] = worst
    out["log_ratio_se"] = float(lr.std(ddof=1) / math.sqrt(n))
    return out


def nested(name, rows, seed):
    errors = [r["error"] for r in rows if "error" in r]
    ok = [r for r in rows if "error" not in r and len(r["seeds"]) == NESTED_SEEDS]
    lr = np.array([[s["log_ratio"] for s in r["seeds"]] for r in ok])  # designs x seeds
    dv = np.array([[s["delta_var"] for s in r["seeds"]] for r in ok])
    off = int(sum(s["rung"] != "L2" or s["passed"] is None for r in ok for s in r["seeds"]))
    fails = int(sum(s["passed"] is False for r in ok for s in r["seeds"]))
    recorded = max((abs(s["log_recorded"] - s["log_ratio"]) for r in ok for s in r["seeds"]), default=0.0)

    def stats(lr, dv):
        spread = float(lr.var(axis=1, ddof=1).mean())  # seed-to-seed variance on one design
        delta = float(dv.mean())  # the variance the reported interval assumes
        between = float(lr.mean(axis=1).var(ddof=1) - spread / lr.shape[1])
        return spread / delta, between

    q = (Q_NESTED, 1 - Q_NESTED) if name != "A0_sim_gauss" else (0.025, 0.975)

    def with_ci(lr, dv, seed):
        cal, between = stats(lr, dv)
        rng = np.random.default_rng(seed)
        boot = np.array([stats(lr[i], dv[i]) for i in (rng.integers(0, len(lr), len(lr)) for _ in range(BOOT))])
        return {"calibration": cal, "calibration_ci": tuple(float(x) for x in np.quantile(boot[:, 0], q)),
                "between": between, "between_ci": tuple(float(x) for x in np.quantile(boot[:, 1], q)),
                "sd_between": math.copysign(math.sqrt(abs(between)), between), "_boot": boot}

    main_ci = with_ci(lr, dv, seed)
    out = {"cell": name, "designs": len(ok), "errors": len(errors), "error_examples": errors[:3],
           "not_l2": off, "fail": fails, "rate": fails / max(lr.size, 1), "max_abs_diff_recorded": recorded,
           # Upper bound on the between-design variance: what a passed injection (a) lets the report say.
           **main_ci, "between_upper": main_ci["between_ci"][1]}
    # Injection (a): a per-design log-SE shift N(0, 0.02^2) adds exactly to each design's log ratio and
    # leaves the delta variance unchanged; the between-design CI must then exclude 0.
    rng = np.random.default_rng(INJECT_SEED)
    shifted = with_ci(lr + rng.normal(0.0, 0.02, (len(lr), 1)), dv, seed)
    shifted.pop("_boot")
    out["inject_between"] = {**shifted, "pass": shifted["between_ci"][0] > 0}
    # Injection (c): the reported interval 30% too narrow (delta variance times 0.7); the calibration
    # CI must exclude 1 from above while the between CI is unchanged.
    narrow = with_ci(lr, 0.7 * dv, seed)
    narrow.pop("_boot")
    out["inject_narrow"] = {**narrow, "pass": narrow["calibration_ci"][0] > 1}
    return out


def _diff(c, key, fmt):
    if f"{key}_minus_a0" not in c:
        return "reference"
    lo, hi = c[f"{key}_minus_a0_ci"]
    return f"{c[f'{key}_minus_a0']:{fmt}} ({lo:{fmt}}, {hi:{fmt}})"


def main():
    d = Path(sys.argv[1])
    summary = {"z_primary": Z_PRIMARY, "q_nested": Q_NESTED, "primary": [], "nested": [], "anchor": None}
    for name in CELLS:
        rows = _load(d / f"f6_{name}.jsonl")
        if rows:
            summary["primary"].append(primary(name, rows, Z95 if name == "A0_sim_gauss" else Z_PRIMARY))
    a0 = next((c for c in summary["primary"] if c["cell"] == "A0_sim_gauss"), None)
    if a0:
        spare = _load(d / "f6_A0_sim_gauss_spare.jsonl")
        sp = primary("A0_sim_gauss_spare", spare, Z95) if spare else None
        def meets(w):
            return w[0] <= ANCHOR_BAND[1] and w[1] >= ANCHOR_BAND[0]

        summary["anchor"] = {"band": ANCHOR_BAND, "nominal_inside": a0["wilson"][0] <= NOMINAL <= a0["wilson"][1],
                             "meets_band": meets(a0["wilson"]), "spare": sp,
                             "spare_meets_band": bool(sp and meets(sp["wilson"]))}
        for c in summary["primary"]:
            c["z_var_over_a0"] = c["z_var"] / a0["z_var"]
            if c["cell"] == "A0_sim_gauss":
                continue
            # Cause (c) is read against A0, not 0: the cell's mean log ratio minus A0's.
            se = math.hypot(c["log_ratio_se"], a0["log_ratio_se"])
            diff = c["log_ratio_mean"] - a0["log_ratio_mean"]
            c["log_ratio_minus_a0"] = diff
            c["log_ratio_minus_a0_ci"] = (diff - c["z"] * se, diff + c["z"] * se)
            # Injection (b), a power check: a 0.01 shift of the log ratio against A0 must be resolvable.
            c["inject_shift"] = {"halfwidth": c["z"] * se, "pass": c["z"] * se < 0.01}
    for name in NESTED_CELLS:
        rows = _load(d / f"f6_{name}_nested.jsonl")
        if rows:
            summary["nested"].append(nested(name, rows, A0_BOOT_SEED if name == "A0_sim_gauss" else BOOT_SEED))
    ref = next((c for c in summary["nested"] if c["cell"] == "A0_sim_gauss"), None)
    boots = {c["cell"]: c.pop("_boot") for c in summary["nested"]}
    for c in summary["nested"]:
        if ref is None or c is ref:
            continue
        # Causes (a) and (b) are routed on the cell minus A0; the two design bootstraps are independent.
        diff = boots[c["cell"]] - boots[ref["cell"]]
        q = (Q_NESTED, 1 - Q_NESTED)
        c["calibration_minus_a0"] = c["calibration"] - ref["calibration"]
        c["calibration_minus_a0_ci"] = tuple(float(x) for x in np.quantile(diff[:, 0], q))
        c["between_minus_a0"] = c["between"] - ref["between"]
        c["between_minus_a0_ci"] = tuple(float(x) for x in np.quantile(diff[:, 1], q))

    print(f"Primary cells (Wilson at z = {Z_PRIMARY:.3f}, A0 at 1.960); branch reads the Wilson bounds against 0.10\n")
    print("| cell | runs | err | not L2 | fails | rate | Wilson | branch | se_ratio low/high | bias low/high "
          "| coverage low/high | mean log ratio (CI) | z var / A0 | max diff |")
    print("|" + " --- |" * 14)
    for c in summary["primary"]:
        lo, hi = c["wilson"]
        clo, chi = c["log_ratio_ci"]
        print(f"| {c['cell']} | {c['runs']} | {c['errors']} | {c['not_l2']} | {c['fail']} | {c['rate']:.3f} | "
              f"{lo:.3f} to {hi:.3f} | {c['branch']} | {c['fail_se_ratio_low']}/{c['fail_se_ratio_high']} | "
              f"{c['fail_bias_low']}/{c['fail_bias_high']} | {c['fail_coverage_low']}/{c['fail_coverage_high']} | "
              f"{c['log_ratio_mean']:+.4f} ({clo:+.4f}, {chi:+.4f}) | {c.get('z_var_over_a0', math.nan):.2f} | "
              f"{c['max_abs_diff_recorded']:.1e} |")
    if summary["anchor"]:
        a = summary["anchor"]
        print(f"\nAnchor: A0 Wilson meets {ANCHOR_BAND}: {a['meets_band']} (1/15 inside: {a['nominal_inside']}); "
              f"spare meets band: {a['spare_meets_band'] if a['spare'] else 'not run'}")
        print("\nAgainst A0 (cause (c), injection (b)):\n")
        print("| cell | mean log ratio minus A0 (CI) | injection (b) half-width |")
        print("|" + " --- |" * 3)
        for c in summary["primary"]:
            if "log_ratio_minus_a0" in c:
                lo, hi = c["log_ratio_minus_a0_ci"]
                print(f"| {c['cell']} | {c['log_ratio_minus_a0']:+.4f} ({lo:+.4f}, {hi:+.4f}) | "
                      f"{c['inject_shift']['halfwidth']:.4f} {'pass' if c['inject_shift']['pass'] else 'FAIL'} |")
    print("\nNested sub-studies (40 designs x 20 refute seeds; CIs Bonferroni over the tested cells)\n")
    print("| cell | designs | err | not L2 | rate | calibration (CI) | sd between | between (CI) "
          "| inject between | inject narrow | calibration - A0 (CI) | between - A0 (CI) | max diff |")
    print("|" + " --- |" * 13)
    for c in summary["nested"]:
        print(f"| {c['cell']} | {c['designs']} | {c['errors']} | {c['not_l2']} | {c['rate']:.3f} | "
              f"{c['calibration']:.2f} ({c['calibration_ci'][0]:.2f}, {c['calibration_ci'][1]:.2f}) | "
              f"{c['sd_between']:+.4f} | {c['between']:.2e} ({c['between_ci'][0]:.2e}, {c['between_ci'][1]:.2e}) | "
              f"{'pass' if c['inject_between']['pass'] else 'FAIL'} | "
              f"{'pass' if c['inject_narrow']['pass'] else 'FAIL'} | {_diff(c, 'calibration', '.2f')} | "
              f"{_diff(c, 'between', '.2e')} | {c['max_abs_diff_recorded']:.1e} |")
    (d / "f6_summary.json").write_text(json.dumps(summary, indent=1, default=float))


if __name__ == "__main__":
    main()

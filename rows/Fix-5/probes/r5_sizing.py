"""Rev 5 sizing: at-target R for every gated positive, plug-in check at the pilot, budget.

Reads the committed pilot (tests/studies/mtp_policy_variance_pilot.csv.gz at 7dac79b) through
the branch's pilot_cells; writes r5_sizing.csv.
"""
import warnings; warnings.filterwarnings("ignore")
import re
import numpy as np, pandas as pd
from scipy.stats import norm, binom
from tests.studies import mtp_policy_variance_properties as m
from tests.studies import mtp_study_tools as tools

pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
Z = 2.576
STEP, CAP = 400, 40_000
pilot = m.committed_pilot()
cells = m.pilot_cells(pilot)
gated = cells[(cells.role == "positive")].copy()
K = len(gated)
P_ROW = 0.95 ** (1 / K)


def min_cov(R):
    return m.min_covered(R, 0.90)


def p_band(rho, R, c):
    s = c * rho / np.sqrt(2 * R)  # SD of the ratio estimate scales with the ratio
    slack_hi, slack_lo = 1.07 - Z * s, 0.93 + Z * s
    return max(norm.cdf((slack_hi - rho) / s) - norm.cdf((slack_lo - rho) / s), 0.0)


def p_clause(rho, R, c):
    s = c * rho / np.sqrt(2 * R)
    return norm.cdf((1.25 + Z * s - rho) / s) - norm.cdf((0.93 + Z * s - rho) / s)


def p_floor(cov, R):
    return float(binom.sf(min_cov(R) - 1, R, cov))


def p_covband(cov, R):
    """Calibration twin: the 99% Clopper-Pearson interval of coverage inside [0.92, 0.98]."""
    lo, hi = m.STUDY.margins.calibration_coverage
    return float(binom.sf(m.min_covered(R, lo) - 1, R, cov) - binom.sf(m.max_covered(R, hi), R, cov))


def p_bias(b, R):
    half = Z / np.sqrt(R); sd = 1 / np.sqrt(R); mg = 0.25
    return float(norm.cdf((mg - half - b) / sd) - norm.cdf((-mg + half - b) / sd))


def p_row(kind, rho, cov, b, R, c):
    if kind == "band":  # the source studies' rule: SE-ratio band and coverage band, no bias clause
        return p_band(rho, R, c) * p_covband(cov, R)
    if kind == "clause":
        return p_clause(rho, R, c) * p_floor(cov, R) * p_bias(b, R)
    return p_floor(cov, R) * p_bias(b, R)  # primary twin


def kind_of(r):
    if r.property == "interval_calibration":
        return "band"
    if r.property == "primary":
        return "primary"
    return "clause"


def smallest(f, start):
    for R in range(start, CAP + 1, STEP):
        if f(R) >= P_ROW:
            return R
    return None


def config(name):
    """One law and n: the set name with the estimator removed."""
    return re.sub(r"_(ltmle|sdr)(?=_|$)", "", name)


gated["c_row"] = gated.se_ratio_sd * np.sqrt(2 * gated.draws) / gated.se_ratio
gated["config"] = gated.set.map(config)
c_config = gated.groupby("config").c_row.max().clip(lower=tools.C_FIT)


def in_margin(kind, rho, cov):
    """Rule S2: the pilot point lies inside the passing region with margin."""
    if kind == "band":
        return abs(rho - 1) <= 0.05 and 0.93 <= cov <= 0.97
    if kind == "clause":
        return 0.95 <= rho <= 1.20 and cov >= 0.93
    return cov >= 0.93


def r_plugin(kind, rho, cov, b, c, start, cap=8_000):
    """Rule S2: least R (multiple of 400, from start, up to cap) with plug-in P >= 0.99."""
    for R in range(start, cap + 1, STEP):
        if p_row(kind, rho, cov, b, R, c) >= 0.99:
            return R
    return None


rows = []
for r in gated.itertuples():
    kind = kind_of(r)
    c = float(c_config[r.config])  # largest pilot c in the configuration, floored at C_FIT
    cov = r.covered / r.draws
    start = 1_000 if kind == "primary" else STEP
    r_t = smallest(lambda R: p_row(kind, 1.0, 0.95, 0.0, R, c), start)
    planned = m.study.PRIMARY_REPLICATES if kind == "primary" else m.REPLICATES[r.set]
    rows.append({"cell": r.cell, "kind": kind, "c": round(c, 3), "pilot_ratio": round(r.se_ratio, 3),
                 "pilot_cov": cov, "pilot_bias": round(r.standardized_bias, 3), "planned": planned,
                 "R_target": r_t, "set": r.set, "seconds": r.seconds,
                 "plugin_at_target_R": round(p_row(kind, r.se_ratio, cov, r.standardized_bias, r_t, c), 3),
                 "plugin_at_8000": round(p_row(kind, r.se_ratio, cov, r.standardized_bias, 8000, c), 3),
                 "flag_S3": p_row(kind, r.se_ratio, cov, r.standardized_bias, r_t, c) < 0.90,
                 "S2": (r_plugin(kind, r.se_ratio, cov, r.standardized_bias, c, r_t)
                        if in_margin(kind, r.se_ratio, cov) else r_t)})
out = pd.DataFrame(rows)
print("K", K, "per-row target", round(P_ROW, 5))
print(out.drop(columns=["set", "seconds"]).to_string())
out.to_csv("r5_sizing.csv", index=False)
# family-wise at target with the per-set R (a set's R is the max over its rows)
R_set = out.groupby("set").R_target.max()
prod = 1.0
for r in out.itertuples():
    prod *= p_row(r.kind, 1.0, 0.95, 0.0, int(R_set[r.set]), r.c)
print("family-wise at target", round(prod, 4))
print(R_set.to_string())

# rev 5 planning counts: S2 at the round-1 pilot, the S3-flagged twins at the 8,000 cap, and the
# two LTMLE sets from the rev 5 diagnosis (r5_diagnosis_summary.txt)
TAU2_R, PRIM_R, TWIN_CAP = 4_000, 1_800, 8_000
plan_R = out.groupby("set").S2.max().fillna(TWIN_CAP).astype(int)  # None: above the cap
for t in ("p4_twin", "p5_twin", "p5_sdr_twin"):
    plan_R[t] = TWIN_CAP
plan_R["pricing_ltmle_tau2"] = TAU2_R
prim_sets = out[out.kind == "primary"].set.unique()
s2_prim = int(out[(out.kind == "primary") & ~out.set.eq("pricing_ltmle_tau3_tail")].S2.max())
print("primary S2 (tau3 ltmle excluded pending the diagnosis)", s2_prim)
for k in prim_sets:
    plan_R[k] = PRIM_R
print("rev 5 planning R"); print(plan_R.to_string())
at = pl = 1.0
for r in out.itertuples():
    R = int(plan_R[r.set])
    at *= p_row(r.kind, 1.0, 0.95, 0.0, R, r.c)
    pl *= p_row(r.kind, r.pilot_ratio, r.pilot_cov, r.pilot_bias, R, r.c)
print("at-target product (the gate) at the planning counts", round(at, 4))
print("plug-in product at the round-1 pilot points (description)", round(pl, 4))

# controls at the planning counts, predictive over the pilot (the branch's pass_table), with the
# twins' coverage-floor factor chosen by rev 4.1's rule (largest factor with power >= 0.95)
rep = dict(m.REPLICATES)
rep.update({k: int(v) for k, v in plan_R.items() if k in rep})
prim = pilot[pilot.property == "primary"]
for f in (0.70, 0.65, 0.60):
    worst = min(m.jeffreys_below(m._covered_at(g, f), len(g), PRIM_R, m.FLOOR_CONTROL_CEILING)
                for _, g in prim.groupby("cell"))
    print("twin coverage-floor factor", f, "worst power at R", PRIM_R, round(worst, 3))
m.study.CONTROL_SE_FACTOR = 0.65
t = m.pass_table(pilot, rep, PRIM_R, cells)
print("controls, weakest eight"); print(t[t.role == "control"].sort_values("probability").head(8).to_string())
print("predictive product of rev 4 (description)", m.family_wise(t))
sec = cells.groupby("set").seconds.mean()
hours = {k: int(plan_R[k]) * sec[k] / 3600 for k in plan_R.index}
print({k: round(v, 2) for k, v in hours.items()}, "total", round(sum(hours.values()), 1))

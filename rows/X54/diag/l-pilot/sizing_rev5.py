"""Rev 5 sizing check and budgets (review 4 M1, M2, m3; plan 5.0 to 5.3).

Run: python sizing_rev5.py [cleverly-tmle checkout] [learned-rule multiple]   (reads committed files
at 69f2ff1e7; the plan's run passes 2.20, the largest learned-rule ratio of time_learned_rule.txt).

Changes from sizing_rev4.py:
- the point regime fit holds 10 regimes, the eight of rev 4 plus the adverse rules 1{W1 < 0} and
  the propensity-index rule (review 4 M1): 10 regime_mean and 9 regime_contrast estimates per
  configuration and law, priced at the rev 4 per-regime rate;
- the learned-rule fit runs on six rule laws, the four of rev 4 plus the anti-aligned equal10_ruleanti
  and unequal_ruleanti (review 4 M2), fold-evaluated on the three equal ones;
- learned_rule_contrast is split into learned_rule_contrast_static and
  learned_rule_contrast_natural (review 4 m3);
- S-l2 adds one adverse known rule per categorical design (review 4 M1, LTMLE): the rule kinds hold
  two rules, so rule_mean has 2 and rule_contrast 4 estimates per point; S-l3's working model keeps
  the rev 4 regimens, so S-l3 is unchanged. The S-l2 cost with and without the adverse rule is
  printed;
- the learned-rule truth's exact value integral is priced per draw at the measured 0.456 ms per
  rule and size (rule_laws_rev5.txt), on top of the truth refits inside the learned-rule multiple.

Prints the keys, the per-key target, each study's largest key and its boundary pass probability at
6,000 and 8,000, the worst-case expected chance raises (every cell of every key on the boundary),
and the budgets at 8,000.
"""
from __future__ import annotations

import io
import math
import subprocess
import sys

import numpy as np
import pandas as pd
from scipy import stats

REPO = sys.argv[1] if len(sys.argv) > 1 else "/home/user/cleverly-tmle"
BASE = "69f2ff1e7"
C_A = 0.925
B_A, R1_A, S_A = 0.10, 0.70, 1.10
CHANCE_TARGET = 0.5
PILOT = 400
STEP = 2_000
Z = float(stats.norm.ppf(0.995))
rng = np.random.default_rng(20261130)


def committed(path: str) -> pd.DataFrame:
    out = subprocess.run(["git", "-C", REPO, "show", f"{BASE}:{path}"], capture_output=True, text=True, check=True)
    return pd.read_csv(io.StringIO(out.stdout))


# ------------------------------------------------------------------ pass probabilities
_THR: dict[int, int] = {}


def threshold(R: int) -> int:
    if R not in _THR:
        lo, hi = 0, R
        while lo < hi:
            mid = (lo + hi) // 2
            low = stats.beta.ppf(0.005, mid, R - mid + 1) if mid else 0.0
            if low >= 0.90:
                hi = mid
            else:
                lo = mid + 1
        _THR[R] = lo
    return _THR[R]


def g1(c, R):
    return stats.binom.sf(threshold(R) - 1, R, c)


def g2(b, R):
    se = 1 / math.sqrt(R)
    return max(stats.norm.cdf((0.25 - Z * se - b) / se) - stats.norm.cdf((-0.25 + Z * se - b) / se), 0.0)


def clause1(r, sd):
    return stats.norm.cdf((0.80 - r - Z * sd) / sd)


def clause2(s, sd):
    return stats.norm.cdf((1.20 - s - Z * sd) / sd)


GRID = np.linspace(C_A, 0.9995, 300)



# ------------------------------------------------------------------ calibration (committed rows)
props = committed("tests/canonical/few_cluster_arm_means/properties.csv")
props_l = committed("tests/canonical/few_cluster_arm_means_ltmle/properties.csv")


def positives(t):
    return t[(t.role == "positive") & t.cell.str.endswith("t_reference")]


def coverage_pool(t):
    p = positives(t)
    return {int(j): g.all_draw_coverage.to_numpy() for j, g in p.groupby("clusters")}


POOL_POINT, POOL_LTMLE = coverage_pool(props), coverage_pool(props_l)
p = positives(props)
SE_SD = float(((p.se_ratio_ci_upper - p.se_ratio_ci_lower) / (2 * Z) * np.sqrt(p.replicates)).quantile(0.9))
c = props[props.role == "control"]
R1_SD = float(((c.paired_se_ratio_ci_upper - c.paired_se_ratio_ci_lower) / (2 * Z) * np.sqrt(c.replicates)).quantile(0.9))


def planning_truth(pool, J, n):
    keys = np.array(sorted(pool))
    j = int(keys[np.argmin(np.abs(keys - J))])
    return rng.choice(pool[j], size=n, replace=True)


# ------------------------------------------------------------------ key enumeration
LADDER = {
    "in_sample": [6, 7, 8, 9, 10, 15, 20, 30, 39],
    "stacked": [6, 7, 8, 9, 10, 15, 20, 30, 39],
    "fold": [8, 9, 10, 15, 20, 30, 39],
    "drtmle": [8, 9, 10, 15, 20, 30, 39],
    "ltmle_in_sample": list(range(6, 21)) + [30, 39],
    "ltmle_cross_fitted": list(range(4, 21)) + [30, 39],
}
BINARY = ["equal10", "unequal_informative", "equal10_arms", "unequal_arms", "equal10_share", "unequal_share", "equal10_crd"]
EQUAL = {"equal10", "equal10_arms", "equal10_share", "equal10_crd", "equal10_share3", "equal10_dose", "equal10_strata"}
UNEQUAL_BINARY = ["unequal_informative", "unequal_arms", "unequal_share"]
NEW = ["equal10_share", "unequal_share", "equal10_crd"]
RULE = ["equal10_rule", "unequal_rule", "equal10_ruleweak", "unequal_ruleweak", "equal10_ruleanti", "unequal_ruleanti"]
EQUAL |= {"equal10_rule", "equal10_ruleweak", "equal10_ruleanti"}
R_STUDY = 8_000
THREE = ["equal10_share3", "unequal_share3"]
DOSE = ["equal10_dose", "unequal_dose"]
STRATA = ["equal10_strata", "unequal_strata"]


def point_keys():
    """{(family, kind): cells per count} for S-l1."""
    keys: dict[tuple[str, str], int] = {}

    def add(f, kind, n):
        keys[(f, kind)] = keys.get((f, kind), 0) + n

    for f in ("in_sample", "stacked", "fold", "drtmle"):
        configs = 1 if f == "drtmle" else 2
        for law in BINARY:
            if f == "fold" and law not in EQUAL:
                continue
            nc = configs + (2 if f == "stacked" and law in UNEQUAL_BINARY else 0)
            if f != "drtmle" and (f != "fold" or law == "equal10_crd"):
                add(f, "att", nc); add(f, "atc", nc)
            if f != "fold":
                add(f, "rr", nc); add(f, "or", nc)
            for k in ("ey_obs", "par", "paf"):
                add(f, k, nc)
            if law in NEW:
                add(f, "ate_transfer", nc); add(f, "arm_mean_transfer", 2 * nc)
            if f in ("in_sample", "stacked"):
                for link in ("identity", "log", "logit"):
                    add(f, f"msm_{link}", 4 * nc)
            if f != "drtmle":
                add(f, "regime_mean", 10 * nc); add(f, "regime_contrast", 9 * nc)
                add(f, "ipsi_mean", 3 * nc); add(f, "ipsi_contrast", 2 * nc)
                add(f, "tilt_mean", 3 * nc); add(f, "tilt_contrast", 2 * nc)
            if f != "fold":
                add(f, "cate_projection", 2 * nc); add(f, "log_crr_projection", 2 * nc)
        if f != "drtmle":
            for law in RULE:
                if f == "fold" and law not in EQUAL:
                    continue
                add(f, "learned_rule_mean", configs); add(f, "learned_rule_contrast_static", configs)
                add(f, "learned_rule_contrast_natural", configs)
                add(f, "known_regime_mean", configs); add(f, "natural_course_mean", configs)
        for law in THREE:
            if f == "fold" and law not in EQUAL:
                continue
            add(f, "arms3_mean", 3 * configs); add(f, "arms3_contrast", 2 * configs)
            if f != "fold":
                add(f, "arms3_rr", 2 * configs); add(f, "arms3_or", 2 * configs)
        if f != "drtmle":
            for law in DOSE:
                if f == "fold" and law not in EQUAL:
                    continue
                add(f, "shift_mean", 3); add(f, "shift_contrast", 2)
        for law in STRATA:
            if f == "fold" and law not in EQUAL:
                continue
            kinds = ["arm_mean", "ate"] if f == "fold" else ["arm_mean", "ate", "rr", "or", "ey_obs", "par", "paf"] + ([] if f == "drtmle" else ["att", "atc"])
            for k in kinds:
                add(f, f"stratum_{k}", 2 * (2 if k == "arm_mean" else 1) * 2 * configs)  # two fits, two strata
    return keys


def designs():
    out = []
    for K in (1, 2, 3):
        for lev in (2, 3):
            for cens in ("none", "censored"):
                out.append((K, lev, cens, "end"))
    for K in (2, 3):
        for lev in (2, 3):
            for cens in ("none", "censored"):
                for outcome in ("survival", "competing"):
                    out.append((K, lev, cens, outcome))
    out += [(1, "continuous", "none", "end"), (2, "continuous", "censored", "end")]
    return out


ADVERSE = True


def regimens(K, lev, msm=False):
    if lev == "continuous":
        return ["natural", "shift+", "shift-"]
    regs = ["never", "always", "rule", "stochastic"] + (["adverse"] if ADVERSE and not msm else [])
    if lev == 2 and K >= 2:
        regs.append("first")
    if lev == 3:
        regs.append("middle")
    return regs


def panel_kinds(K, lev, outcome):
    """{kind: estimates per (size law, mechanism)} of one design."""
    points = 1 if outcome == "end" else K * (1 if outcome == "survival" else 2)
    if lev == "continuous":
        return {"policy_mean": 3 * points, "policy_contrast": 2 * points}
    extra = sum(r in ("first", "middle") for r in regimens(K, lev))
    kinds = {
        "arm_mean_always_never": 2, "contrast_always_never": 1, "rule_mean": 1 + ADVERSE, "rule_contrast": 2 * (1 + ADVERSE),
        "stochastic_mean": 1, "stochastic_contrast": 2,
    }
    if extra:
        kinds["arm_mean_static"] = extra
        kinds["contrast_static"] = 2 * extra
    return {k: v * points for k, v in kinds.items()}


def ltmle_keys():
    keys = {}
    for fam in ("ltmle_in_sample", "ltmle_cross_fitted"):
        for d in designs():
            for kind, n in panel_kinds(d[0], d[1], d[3]).items():
                keys[(fam, d, kind)] = n * 2 * 2  # two size laws, two mechanisms
    return keys


def msm_keys():
    keys = {}
    for fam in ("ltmle_in_sample", "ltmle_cross_fitted"):
        for d in designs():
            if d[1] == "continuous":
                continue
            coefficients = 5 if d[3] == "end" else 6
            for link in ("identity", "log", "logit"):
                keys[(fam, d, f"msm_{link}")] = coefficients * 2 * 2
    return keys


KEYS = {
    "S-l1": {k: (LADDER[k[0]], n) for k, n in point_keys().items()},
    "S-l2": {k: (LADDER[k[0]], n) for k, n in ltmle_keys().items()},
    "S-l3": {k: (LADDER[k[0]], n) for k, n in msm_keys().items()},
}
K_TOTAL = sum(len(v) for v in KEYS.values())
PER_KEY = 1 - CHANCE_TARGET / K_TOTAL
print(f"keys: " + ", ".join(f"{s} {len(v)}" for s, v in KEYS.items()) + f"; total K {K_TOTAL}; per-key target {PER_KEY:.5f}")
for s, v in KEYS.items():
    cells = {k: len(l) * n for k, (l, n) in v.items()}
    big = max(cells, key=cells.get)
    print(f"{s}: cells per key median {int(np.median(list(cells.values())))}, max {cells[big]} ({big}), total cells {sum(cells.values())}")
print(f"calibration: SE-ratio per-draw SD (q90) {SE_SD:.2f}, paired-ratio per-draw SD (q90) {R1_SD:.2f}")


# ------------------------------------------------------------------ boundary cap
def boundary_cell(R):
    return g1(C_A, R) * g2(B_A, R) * clause1(R1_A, R1_SD / math.sqrt(R)) * clause2(S_A, SE_SD / math.sqrt(R))


def boundary_R(n):
    R = 4_000
    while boundary_cell(R) ** n < PER_KEY:
        R += STEP
    return R


caps = {}
for s, v in KEYS.items():
    nmax = max(len(l) * n for l, n in v.values())
    caps[s] = boundary_R(nmax)
    print(f"{s}: R_cap (largest key, {nmax} cells, every cell on the boundary) {caps[s]}")
for R in (4_000, 6_000, 8_000, 10_000, 12_000):
    print(f"boundary cell pass at R {R}: G1 {g1(C_A, R):.8f}, all four {boundary_cell(R):.8f}")


# ------------------------------------------------------------------ worst case at the study R
for R in (6_000, R_STUDY):
    expected = 0.0
    for v in KEYS.values():
        for l, n in v.values():
            expected += 1 - boundary_cell(R) ** (len(l) * n)
    print(f"R {R}: worst-case expected chance raises over all {K_TOTAL} keys (every cell on the boundary) {expected:.4f}")
for s_, v in KEYS.items():
    nmax = max(len(l) * n for l, n in v.values())
    print(f"{s_}: largest key {nmax} cells; boundary pass at 6000 {boundary_cell(6_000) ** nmax:.6f}, at {R_STUDY} {boundary_cell(R_STUDY) ** nmax:.6f} (target {PER_KEY:.5f})")
study_R = {name: R_STUDY for name in KEYS}


# ------------------------------------------------------------------ budgets
timing = committed("tests/canonical/few_cluster_arm_means/pilot-timing.csv")
timing = timing[timing.clusters.notna()].copy()
timing["fam"] = timing.fit.str.replace(r"_(known|estimated)-.*", "", regex=True)
RATE_COLUMN = {"in_sample": "tmle_in_sample", "stacked": "tmle_stacked", "fold": "tmle_fold_evaluated", "drtmle": "drtmle"}
rates = timing.pivot_table(index="clusters", columns="fam", values="main_seconds")


def point_rate(f, J):
    col = rates[RATE_COLUMN[f]].dropna()
    if J <= col.index.max():
        return float(np.interp(J, col.index, col.values))
    return float(col.iloc[-1] * J / col.index.max())  # beyond 39 clusters: linear in rows


# The learned-rule fit with the interacted learner plus its truth refits, as a multiple of the
# plain fit: the larger of in-sample known and stacked estimated over 10 and 39 clusters
# (time_learned_rule.txt).
LEARNED = float(sys.argv[2]) if len(sys.argv) > 2 else 2.18
# Option multipliers of the plain fit (review 2 D6, the larger of in-sample known and stacked
# estimated, scaled to the declared option sizes; the pilot measures each).
MULT = {"plain": 1.0, "msm": 3 * 1.0, "regime10": 1 + 1.03 * 10 / 4, "ipsi3": 1 + 0.31 * 3 / 2, "tilt3": 1.5,
        "projection": 2 * 1.02, "learned": LEARNED, "arms3": 1.5, "dose3": 6.0, "stratum": 1.0}


VALUE_INTEGRAL = 0.0388 / 85


def sl1_seconds_per_replicate():
    total = 0.0
    for f in ("in_sample", "stacked", "fold", "drtmle"):
        configs = 1 if f == "drtmle" else 2
        for J in LADDER[f]:
            r = point_rate(f, J)
            for law in BINARY:
                if f == "fold" and law not in EQUAL:
                    continue
                nc = configs + (2 if f == "stacked" and law in UNEQUAL_BINARY else 0)
                fits = MULT["plain"] + (MULT["projection"] if f != "fold" else 0)
                if f in ("in_sample", "stacked"):
                    fits += MULT["msm"]
                if f != "drtmle":
                    fits += MULT["regime10"] + MULT["ipsi3"] + MULT["tilt3"]
                total += nc * fits * r
            if f != "drtmle":
                for law in RULE:
                    if f == "fold" and law not in EQUAL:
                        continue
                    total += configs * MULT["learned"] * r
                    # the truth's value integral (rule_laws_rev5.txt): 38.8 ms for five fold rules
                    # over 17 sizes, so 0.456 ms per rule and size, whatever the count
                    rules = 1 if f == "in_sample" else 5
                    sizes = 1 if law in EQUAL else 17
                    total += configs * rules * sizes * VALUE_INTEGRAL
            for law in THREE:
                if f == "fold" and law not in EQUAL:
                    continue
                total += configs * MULT["arms3"] * r
            if f != "drtmle":
                for law in DOSE:
                    if f == "fold" and law not in EQUAL:
                        continue
                    total += 1 * MULT["dose3"] * r
            for law in STRATA:
                if f == "fold" and law not in EQUAL:
                    continue
                total += configs * MULT["stratum"] * (r + point_rate(f, 2 * J))  # row stratum at J, cluster stratum at 2J
    return total


LT = {"x": {4: 0.0644, 10: 0.0597, 20: 0.0685, 39: 0.0864}, "i": {4: 0.0421, 10: 0.0374, 20: 0.0431, 39: 0.0476}}


def unit_rate(fam, J):
    t = LT["x" if fam == "ltmle_cross_fitted" else "i"]
    base = 0.012 if fam == "ltmle_cross_fitted" else 0.0063
    js = sorted(t)
    return base * float(np.interp(J, js, [t[j] for j in js])) / t[10]


def units(msm=False):
    u = 0.0
    for d in designs():
        if d[1] == "continuous":
            if not msm:
                u += 3 * d[0] * 3  # three policies, density route about 3 times the rate
            continue
        u += len(regimens(d[0], d[1], msm)) * d[0] * (3 if msm else 1)
    return u


def ltmle_seconds(msm=False):
    est = 1.15
    return {fam: sum(units(msm) * unit_rate(fam, J) * (1 + est) * 2 for J in LADDER[fam]) for fam in ("ltmle_in_sample", "ltmle_cross_fitted")}


h = lambda s: s / 3600
sl1 = sl1_seconds_per_replicate()
sl2 = ltmle_seconds()
sl3 = ltmle_seconds(msm=True)
print(f"S-l2 node-regimen units {units():.0f}; S-l3 link-node-regimen units {units(True):.0f}")
for name, per, R in (("S-l1", sl1, study_R["S-l1"]), ("S-l2", sum(sl2.values()), study_R["S-l2"]), ("S-l3", sum(sl3.values()), study_R["S-l3"])):
    ladder_counts = 9 if name == "S-l1" else 18
    print(f"{name}: CPU s per replicate over the ladders {per:.1f}; property at R {R}: {h(per * R):.0f} CPU-h; "
          f"at R_cap {caps[name]}: {h(per * caps[name]):.0f}; pilot (400 draws, every count): {h(per * PILOT):.0f}")
for fam, s in sl2.items():
    print(f"  S-l2 {fam}: {h(s * study_R['S-l2']):.0f} CPU-h")
for fam, s in sl3.items():
    print(f"  S-l3 {fam}: {h(s * study_R['S-l3']):.0f} CPU-h")

ADVERSE = False
sl2_rev4 = ltmle_seconds()
print(f"S-l2 without the adverse rule: units {units():.0f}, {h(sum(sl2_rev4.values()) * R_STUDY):.0f} CPU-h; the adverse rule adds "
      f"{h((sum(sl2.values()) - sum(sl2_rev4.values())) * R_STUDY):.0f} CPU-h, "
      f"{100 * (sum(sl2.values()) / sum(sl2_rev4.values()) - 1):.1f}% of S-l2 and "
      f"{100 * (sum(sl2.values()) - sum(sl2_rev4.values())) / (sum(sl2_rev4.values()) + sum(sl3.values())):.1f}% of S-l2 and S-l3 together")

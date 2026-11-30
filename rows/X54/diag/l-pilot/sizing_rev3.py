"""Rev 3 sizing rule and budgets (review 2 B2, m5; plan 5.0 to 5.3).

Run: python sizing_rev3.py [cleverly-tmle checkout] [adequacy coverage, default 0.925]   (reads committed files at 69f2ff1e7).

1. Enumerates every key of S-l1, S-l2 and S-l3 with its cells per count, as plan 1.2 and 5.1 to
   5.3 declare them, and counts the keys K of the three studies.
2. Per-key target 1 - 0.5 / K (at most 0.5 expected chance raises over all keys).
3. R_cap: the smallest R in steps of 2,000 from 4,000 at which the largest key passes with the
   per-key target when every cell sits on the adequacy boundary (coverage 0.925, |bias| 0.10 SD,
   paired ratio 0.70, SE ratio 1.10). Each cell's truncated predictive pass probability is at
   least its boundary value, so the declared rule never needs more than R_cap.
4. Simulates the declared rule: 400-draw pilots at every ladder count, with planning truths drawn
   from the committed arm-mean coverage at the same count; predicted floor; Jeffreys posterior of
   each cell restricted to the adequacy region; per-key R; study R = the largest key's.
5. Budgets at the simulated study R from measured rates per count (committed pilot-timing.csv for
   point fits, review 2 D5 for LTMLE) and per option (review 2 D6).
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
C_A = float(sys.argv[2]) if len(sys.argv) > 2 else 0.925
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
                add(f, "regime_mean", 8 * nc); add(f, "regime_contrast", 7 * nc)
                add(f, "ipsi_mean", 3 * nc); add(f, "ipsi_contrast", 2 * nc)
                add(f, "tilt_mean", 3 * nc); add(f, "tilt_contrast", 2 * nc)
                add(f, "learned_rule_mean", nc); add(f, "learned_rule_contrast", 2 * nc)
                add(f, "known_regime_mean", nc); add(f, "natural_course_mean", nc)
            if f != "fold":
                add(f, "cate_projection", 2 * nc); add(f, "log_crr_projection", 2 * nc)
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


def regimens(K, lev):
    if lev == "continuous":
        return ["natural", "shift+", "shift-"]
    regs = ["never", "always", "rule", "stochastic"]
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
        "arm_mean_always_never": 2, "contrast_always_never": 1, "rule_mean": 1, "rule_contrast": 2,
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


# ------------------------------------------------------------------ simulated rule
def predicted_floor(ladder, hits_by_count):
    """Smallest ladder count from which no cell's Jeffreys 99% upper end lies below 0.90."""
    floor = ladder[-1] + 1
    for J in reversed(ladder):
        h = hits_by_count[J]
        upper = stats.beta.ppf(0.995, h + 0.5, PILOT - h + 0.5)
        if (upper < 0.90).any():
            break
        floor = J
    return floor


R_GRID = list(range(4_000, 40_001, STEP))
G1_TABLE = {R: g1(GRID, R) for R in R_GRID}


def g1_trunc_fast(hits, R):
    a = hits[:, None] + 0.5
    b = PILOT - hits[:, None] + 0.5
    logpdf = stats.beta.logpdf(GRID[None, :], a, b)
    w = np.exp(logpdf - logpdf.max(axis=1, keepdims=True))
    return (w * G1_TABLE[R][None, :]).sum(axis=1) / w.sum(axis=1)


def key_R(ladder, n, pool):
    hits = {J: rng.binomial(PILOT, planning_truth(pool, J, n)) for J in ladder}
    F = predicted_floor(ladder, hits)
    use = np.concatenate([hits[J] for J in ladder if J >= F]) if F <= ladder[-1] else np.array([], dtype=int)
    if use.size == 0:
        return 4_000, 0
    uniq, counts = np.unique(use, return_counts=True)
    for R in R_GRID:
        other = g2(B_A, R) * clause1(R1_A, R1_SD / math.sqrt(R)) * clause2(S_A, SE_SD / math.sqrt(R))
        logp = (counts * np.log(np.clip(g1_trunc_fast(uniq, R) * other, 1e-300, 1))).sum()
        if logp >= math.log(PER_KEY):
            return R, use.size
    return None, use.size


SIMS = 5
study_R = {}
for s, v in KEYS.items():
    pool = POOL_POINT if s == "S-l1" else POOL_LTMLE
    rs = []
    for _ in range(SIMS):
        rmax = 0
        for (ladder, n) in v.values():
            R, _n = key_R(ladder, n, pool)
            rmax = max(rmax, R if R is not None else 10**9)
        rs.append(rmax)
    study_R[s] = int(np.median(rs))
    print(f"{s}: simulated study R over {SIMS} pilots {sorted(rs)}; median {study_R[s]}; cap {caps[s]}")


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


# Option multipliers of the plain fit (review 2 D6, the larger of in-sample known and stacked
# estimated, scaled to the declared option sizes; the pilot measures each).
MULT = {"plain": 1.0, "msm": 3 * 1.0, "regime8": 1 + 1.03 * 8 / 4, "ipsi3": 1 + 0.31 * 3 / 2, "tilt3": 1.5,
        "projection": 2 * 1.02, "learned": 1.18 + 1.0, "arms3": 1.5, "dose3": 6.0, "stratum": 1.0}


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
                    fits += MULT["regime8"] + MULT["ipsi3"] + MULT["tilt3"] + MULT["learned"]
                total += nc * fits * r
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
        u += len(regimens(d[0], d[1])) * d[0] * (3 if msm else 1)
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

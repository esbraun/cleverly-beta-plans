"""Candidates (b, clustered shape) on the D-F18-2 re-read: the 5.5 bars, and B-1's plug-in forecast of the
registered gates at their N (guide/studies.md 248-258). Exploratory on dev; the held block is read by joint2.py.

PYTHONPATH=src:. python sel2.py <rr2_dev.json> [F_is]
"""
import json, math, sys
import numpy as np
from scipy import stats
from tests.studies import sparse_arm_support as s

D = json.load(open(sys.argv[1])); FIS = float(sys.argv[2]) if len(sys.argv) > 2 else 160.0
F, FATT, NMIN, Z99 = 20.0, 24.0, 200, 2.5758
by = {c.name: c for c in s.CELLS}
NEW = ("scale_L0.0065_noid", "scale_L0.0065_id", "scale_IS", "scale_rigidQ", "scale_noise30")
GATED = [(c, e, True) for c, e in s.CALIBRATION] + [(c, e, False) for c, e in s.COVERAGE]
GATED += [(c, e, True) for c in NEW for e in ("ey1", "ate")]
BARS = set((c, e) for c, e, _ in GATED) | {(n, "att") for n in s.ATT_POOL}
stem = lambda key: key.split(":")[1].split("[")[0]
def floor(key, e):
    fl = F if e["cf"] else FIS
    return max(fl, FATT) if stem(key) in ("att", "atc") else fl
def vkey(e, b, shape):
    return f"b{b:+.1f}|{shape}" if e["id"] else f"b{b:+.1f}"
def cp(k, n, a=0.01):
    return (stats.beta.ppf(a / 2, k, n - k + 1) if k > 0 else 0.0)
def upper95(k, n): return 1.0 if k >= n else float(stats.beta.ppf(0.95, k + 1, n - k))
rng = np.random.default_rng(7)
def ratio_sb(hw, psi):
    n = len(hw); r = float(np.mean(hw) / np.std(psi, ddof=1))
    bs = [np.mean(hw[i]) / np.std(psi[i], ddof=1) for i in (rng.integers(0, n, n) for _ in range(300))]
    return r, float(np.std(bs))
def p_cov_plugin(c, N):
    x = s.xstar(int(N)); return float(stats.binom.sf(x - 1, int(N), c))
def p_ratio_plugin(r, sb, n, N):
    sf = sb * math.sqrt(n / N); return float(stats.norm.cdf((r - s.RATIO_BAR) / sf - Z99))
def need_N(c, r, sb, n, gated_ratio, share):
    for N in range(400, 24001, 400):
        p = p_cov_plugin(c, N) * (p_ratio_plugin(r, sb, n, N) if gated_ratio else 1.0)
        if p >= 0.90: return N, math.ceil(N / share / 400) * 400
    return None, None

def reading(key, e, v):
    clab = np.array(e["clab"]); m = np.array(e["ok"]) & (clab >= floor(key, e))
    n = int(m.sum())
    if n < NMIN: return None
    cov = np.array(e["v"][v]["cov"])[m]; hw = np.array(e["v"][v]["hw"])[m]; psi = np.array(e["psi"])[m]
    r, sb = ratio_sb(hw, psi)
    return {"n": n, "share": n / len(clab), "k": int(cov.sum()), "c": float(cov.mean()), "r": r, "sb": sb}

shapes = sorted({k.split("|")[1] for e in D.values() if e["id"] for k in e["v"]})
cands = [(b, sh) for b in (-1.0, -0.5, 0.0, 1.0) for sh in shapes]
print(f"F_is {FIS:.0f}; NMIN {NMIN}; candidates {len(cands)}")
summary = []
for b, sh in cands:
    fails, over, unread, ratios, b1, needs = [], [], [], [], [], {}
    for key, e in D.items():
        name, est = key.split(":", 1)
        if (name, est) not in BARS and not (e["role"] == "bar" and name.startswith("scale")):
            continue
        rd = reading(key, e, vkey(e, b, sh))
        if rd is None: unread.append(key); continue
        if upper95(rd["k"], rd["n"]) < 0.940: fails.append(f"{key} cov {rd['c']:.3f}")
        if rd["r"] + 1.2816 * rd["sb"] < 0.97: fails.append(f"{key} r {rd['r']:.3f}")
        if rd["r"] - 1.2816 * rd["sb"] > 1.10: over.append(f"{key} r {rd['r']:.3f}")
        ratios.append(rd["r"])
    # stratum and bands, pooled per group (clustered sparse bars for the stratum)
    for grp, sel in (("arm", lambda k: stem(k) in ("ey1", "ey0", "ey")), ("con", lambda k: stem(k) == "ate")):
        for lab, lo, hi, cfac, bar in (("near", 20, 80 / 3, False, 0.92), ("bound", 20, 40, False, 0.92), ("stratum", 0, 20, True, 0.935)):
            kk = nn = 0
            for key, e in D.items():
                if not (e["cf"] and e["role"] == "bar" and sel(key)): continue
                if cfac and not (e["id"] and not key.startswith(("iid_", "ct_"))): continue
                c = np.array(e["cfac"] if cfac else e["clab"]); ok = np.array(e["ok"]) & (c >= lo) & (c < hi)
                if cfac: ok &= np.array(e["clab"]) >= F
                cov = np.array(e["v"][vkey(e, b, sh)]["cov"]); kk += int(cov[ok].sum()); nn += int(ok.sum())
            if nn >= NMIN and cp(kk, nn) < bar: fails.append(f"{grp} {lab} {kk/nn:.4f} lo99 {cp(kk, nn):.3f}")
    # B-1: plug-in pass probability of each registered gate at its registered R
    for cell, est, gr in GATED:
        key = f"{cell}:{est}"; e = D.get(key)
        if e is None: continue
        rd = reading(key, e, vkey(e, b, sh))
        if rd is None: b1.append((0.0, key + " unread")); continue
        R = by[cell].R if cell in by else 2000
        N = R * rd["share"]
        p = p_cov_plugin(rd["c"], N) * (p_ratio_plugin(rd["r"], rd["sb"], rd["n"], N) if gr else 1.0)
        b1.append((p, key)); needs[key] = (R, need_N(rd["c"], rd["r"], rd["sb"], rd["n"], gr, rd["share"]), round(rd["r"], 3), round(rd["c"], 3))
    low = sorted(b1)[:5]
    nb1 = sum(p < 0.90 for p, _ in b1)
    summary.append((b, sh, len(fails), len(over), nb1, float(np.mean(ratios))))
    print(f"\nb {b:+.1f} {sh:9s}: bar fails {len(fails)} {fails[:4]} | over>1.10 {len(over)} {over[:3]} | "
          f"mean SE/SD {np.mean(ratios):.4f} | B-1 readings under 0.90: {nb1} lowest {[(round(p,3),k) for p,k in low]}")
    if b == 0.0 and sh == "br2.42" or b == -1.0 and sh == "br0.00":
        for key, (R, (Nsup, Rneed), r, c) in sorted(needs.items()):
            print(f"    need {key:32s} R_reg {R:5d} cov {c} ratio {r} -> supported N {Nsup} R {Rneed}")
print("\nsummary (b, shape, bar fails, over-width, B-1 shortfalls, mean SE/SD):")
for row in sorted(summary, key=lambda r: (r[2] + r[4] > 0, r[5])):
    print("  ", row)

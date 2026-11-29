"""The fixed sizing path of plan 5.1 (rev 7), for both consistent families.

Rule, per family, with margin 0.25, z = 2.5758, refused share s and ceiling R_max:
  * a row with b_u = |mean| + z / sqrt(R_p) >= 0.25 is read (after diagnosis);
  * every other row is declared; P(equivalent) at R at |b| + ceil(s R) * 3.5 / R, taken
    predictively (true bias ~ N(mean, 1 / R_p)) when |mean| > 3 / sqrt(R_p), at the mean otherwise;
  * the family pass is the product over declared rows times, per cell,
    P(Binomial(R, s) <= floor(0.01 R));
  * R is the smallest multiple of 400 in [2,000, R_max] with family pass >= 0.95.
If none exists: drivers are taken greedily at s = 0.005, the declaration limit (the declared row
with the smallest P(equivalent) at R_max, ties broken by (law, cell, row), until the family without
the drivers passes at R_max); each driver gets an extended pilot at R_p = 4,000 and the rule is
applied again at the updated share s1 (<= 0.005); then the drivers still declared are read in
step 1's order until the family passes at R_max.  The family pass falls as s rises, so reading
every driver always passes at s1 <= 0.005: the path ends within R_max.

The extended pilot cannot be run here.  The sweep assumes it reads the same |mean| as the engine
pilot, at R_p = 4,000, and also prints the largest |mean| at R_p = 4,000 that stays declared.
Usage (from this folder): family7.py"""
import math, re
import numpy as np
from scipy.stats import norm, binom

z, m, TAIL, RP_EXT, S_STEP1 = 2.5758, 0.25, 3.5, 4000, 0.005
X, W = np.polynomial.hermite_e.hermegauss(60); W = W / W.sum()
pequ = lambda b, R: norm.cdf(np.sqrt(R) * (m - np.abs(b)) - z) - norm.cdf(-np.sqrt(R) * (m + np.abs(b)) + z)


def p_row(b, rp, R, s):
    sh = math.ceil(s * R) * TAIL / R
    if abs(b) > 3 / math.sqrt(rp):
        return float(np.sum(W * pequ(np.abs(b + X / math.sqrt(rp)) + sh, R)))
    return float(pequ(abs(b) + sh, R))


def family(rows, ncells, R, s):
    p = np.prod([p_row(b, rp, R, s) for b, rp in rows]) if rows else 1.0
    return p * binom.cdf(math.floor(0.01 * R + 1e-9), R, s) ** ncells


def smallest_R(rows, ncells, s, top):
    return next((R for R in range(2000, top + 1, 400) if family(rows, ncells, R, s) >= 0.95), None)


def declared(rows):
    return [(k, b, rp) for k, b, rp in rows if abs(b) + z / math.sqrt(rp) < 0.25]


def greedy(rows, pool, ncells, rmax, s):
    """Keys taken from `pool` until the family without them passes at R_max."""
    out = []
    while family([(b, rp) for k, b, rp in rows if k not in out], ncells, rmax, s) < 0.95:
        cand = [(p_row(b, rp, rmax, s), k) for k, b, rp in rows if k in pool and k not in out]
        if not cand:
            return out, False
        out.append(min(cand)[1])
    return out, True


def path(rows, ncells, rmax, s, ext_mean=None, s1=None):
    """rows: list of (key, mean, R_p).  ext_mean: key -> |mean| read by the extended pilot.
    s: the share of the engine pilot; s1: the share after the extended pilots (default s)."""
    s1 = s if s1 is None else s1
    d = declared(rows)
    R = smallest_R([(b, rp) for _, b, rp in d], ncells, s, rmax)
    if R is not None:
        return dict(R=R, drivers=[], read_after=[], read_bu=[k for k, *_ in rows if k not in {x[0] for x in d}])
    drivers, ok = greedy(d, {k for k, *_ in d}, ncells, rmax, S_STEP1)
    assert ok
    ext = [(k, (ext_mean or {}).get(k, b) if k in drivers else b, RP_EXT if k in drivers else rp) for k, b, rp in rows]
    d2 = declared(ext)
    read_bu = [k for k, *_ in ext if k not in {x[0] for x in d2}]
    still = [k for k in drivers if k in {x[0] for x in d2}]
    reads = []
    for k in still:  # step 3: in step 1's order, at the updated share
        if family([(b, rp) for kk, b, rp in d2 if kk not in reads], ncells, rmax, s1) >= 0.95:
            break
        reads.append(k)
    final = [(b, rp) for k, b, rp in d2 if k not in reads]
    R = smallest_R(final, ncells, s1, rmax)
    assert R is not None, "path did not end within R_max"
    return dict(R=R, drivers=drivers, read_bu=read_bu, read_after=reads)


def ipsi_rows():
    rows, ncells = [], 0
    for law, f in (("S", "own6_S_ipsi.txt"), ("S0", "own6_S0_ipsi.txt")):
        for l in open(f):
            if " R=" in l and l.split()[2] not in ("truth", "r1+b1"):
                ncells += 1
                for j, b in enumerate(re.findall(r"mean/ownSD ([+-]\d+\.\d+)", l)):
                    rows.append(((law, l.split()[2], j), float(b), 1000))
    return rows, ncells


def static_rows():
    S = "g1 g2 q1 q2 q3 h1 h2 r1 b1 b2 b3 p1 p2 g1+h1 g1+r1 q1+h1 q1+r1 h1+r1 h1+p1 r1+p1 b1+p1 b2+p2".split()
    S0 = "g1 g2 h1 h2 b2 b3 b4 p1 p2 g1+h1 h1+p1 b2+p2 b4+p1".split()
    rows = {}
    for law, files, cons in (("S", ["own_S_static.txt", "own_S_static_c.txt"], S),
                             ("S0", ["own_S0_static.txt", "own_S0_static_c.txt"], S0)):
        for f in files:
            for l in open(f):
                if " R=" in l and l.split()[2] in cons:
                    for k, mo in re.findall(r"\| (\S+): mean/ownSD ([+-]\d+\.\d+)", l):
                        rows[(law, l.split()[2], k)] = float(mo)
    return [(k, b, 400) for k, b in rows.items()], len(S) + len(S0)


IPSI_RMAX, STATIC_RMAX = 5600, 4000
ipsi, nc_i = ipsi_rows()
stat, nc_s = static_rows()
CLIFF = ("S", "h1+r1", 4)
assert len(ipsi) == 162 and nc_i == 27 and len(stat) == 105 and nc_s == 35
assert abs(dict((k, b) for k, b, _ in ipsi)[CLIFF] + 0.185) < 1e-9

print(f"IPSI: {nc_i} cells, {len(ipsi)} rows, R_max {IPSI_RMAX}; static: {nc_s} cells, {len(stat)} rows,"
      f" R_max {STATIC_RMAX} (static pilots are at R_p = 400; the rule needs the engine pilot there)")
for s in (0.003, 0.004, 0.005):
    pi = path(ipsi, nc_i, IPSI_RMAX, s)
    ps = smallest_R([(b, rp) for _, b, rp in stat], nc_s, s, STATIC_RMAX)
    print(f"share {s}: IPSI R {pi['R']} (read by b_u: {pi['read_bu']}, drivers {pi['drivers']});"
          f" static, every row declared, R {ps}")

print("\nIPSI cliff sweep, S h1+r1 ie[2] at engine-pilot |mean| b (share 0.003 and 0.005); the extended")
print("pilot is assumed to read the same |mean| at R_p = 4,000:")
for s in (0.003, 0.005):
    for b in (0.185, 0.170, 0.168, 0.165, 0.160, 0.150, 0.140, 0.130, 0.120):
        rows = [(k, (-b if k == CLIFF else v), rp) for k, v, rp in ipsi]
        open_R = smallest_R([(x, rp) for _, x, rp in declared(rows)], nc_i, s, 40000)
        p = path(rows, nc_i, IPSI_RMAX, s)
        print(f"  s {s} b {b:.3f}: unbounded R {open_R}; fixed path R {p['R']}, drivers {p['drivers']},"
              f" read after extension (b_u at 4,000) {[k for k in p['read_bu'] if k in p['drivers']]},"
              f" read as still forcing R > R_max {p['read_after']}")

for s in (0.003, 0.005):
    lo, hi = 0.0, 0.25 - z / math.sqrt(RP_EXT)
    for _ in range(40):
        mid = (lo + hi) / 2
        rows = [(k, (-mid if k == CLIFF else v), (RP_EXT if k == CLIFF else rp)) for k, v, rp in ipsi]
        ok = smallest_R([(x, rp) for _, x, rp in declared(rows)], nc_i, s, IPSI_RMAX) is not None
        lo, hi = (mid, hi) if ok else (lo, mid)
    print(f"share {s}: largest |mean| of the cliff row at R_p = 4,000 that stays declared within R_max: {lo:.3f}"
          f" (b_u at 4,000 reaches 0.25 at {0.25 - z / math.sqrt(RP_EXT):.3f})")

# Review 7's share-update scenarios (r7_share_update.py): the cliff row at 0.150 or 0.160 and the
# next three h-cell ie rows read higher; the extended pilot moves s from 0.003 to s1.
vals = dict((k, b) for k, b, _ in ipsi)
top = [k for _, k in sorted(((abs(b), k) for k, b, _ in ipsi), reverse=True) if k != CLIFF][:3]
print("\nshare update (drivers at s = 0.005; extended pilot assumed to read the same |mean|):")
for name, shift, s1 in (("cliff 0.150", {CLIFF: -0.035}, 0.005),
                        ("cliff 0.150 + 3 rows +0.03", {CLIFF: -0.035, **{k: 0.03 for k in top}}, 0.005),
                        ("cliff 0.150 + 3 rows +0.03", {CLIFF: -0.035, **{k: 0.03 for k in top}}, 0.004),
                        ("cliff 0.160 + 3 rows +0.02", {CLIFF: -0.025, **{k: 0.02 for k in top}}, 0.004)):
    # r7_share_update.py's convention: |mean| moves up by the shift (down for a negative shift)
    rows = [(k, (b - shift[k] if b < 0 else b + shift[k]) if k in shift else b, rp) for k, b, rp in ipsi]
    p = path(rows, nc_i, IPSI_RMAX, 0.003, s1=s1)
    every = family([(b, rp) for k, b, rp in declared(rows) if k not in p["drivers"]], nc_i, IPSI_RMAX, s1)
    print(f"  {name}, s 0.003 -> {s1}: drivers {p['drivers']}; family with every driver read at R_max {every:.4f};"
          f" read {p['read_after']}; R {p['R']}")

# Worst case, at R_max, with an extended pilot of every consistent cell (4,000 fits each).
ipsi_other = 18 * 2000 + 8000 + 4000 + 8000 + 20500 + 2000 + 2000
ipsi_now = 27 * 4400 + ipsi_other
ipsi_worst = 27 * IPSI_RMAX + ipsi_other + 27 * RP_EXT
stat_now = 129000
stat_worst = stat_now + 35 * (STATIC_RMAX - 2000) + 35 * RP_EXT
print(f"\nIPSI cost: central {ipsi_now} equivalents, {ipsi_now * 2.5 / 3600:.1f} CPU-h;"
      f" at R_max {27 * IPSI_RMAX + ipsi_other} ({(27 * IPSI_RMAX + ipsi_other) * 2.5 / 3600:.1f} h);"
      f" worst case with 27 extended pilots {ipsi_worst} ({ipsi_worst * 2.5 / 3600:.1f} h)")
print(f"static cost: central {stat_now} equivalents, {stat_now * 1.5 / 3600:.1f} CPU-h;"
      f" worst case at R_max with 35 extended pilots {stat_worst} ({stat_worst * 1.5 / 3600:.1f} h)")

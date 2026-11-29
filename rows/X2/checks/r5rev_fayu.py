# Review 5 (plan rev 5), F2's fix. 3.1 fay_adjusted (combined=True): u is the largest power of ten
# from 1e3 down to 1e-6 dividing every positive full-sample and replicate weight to 1e-9
# relative; a weight is unadjusted when |w_r - t w| <= (u/2)(1 + t), t in {rho, 2 - rho}.
# Part 1: T8's witnesses (median 500 integer, median 5,000 two decimals, the 0.6-scaled PSU) and
# an unrounded float file. Part 2: does integer rounding itself flip the m > 1 pattern of an
# unadjusted file (the groups of 1.1 item 3) when weights are small against u?
import numpy as np

def unit(vals):
    v = vals[vals > 0]
    for k in range(3, -7, -1):
        u = 10.0 ** k
        q = v / u
        if np.all(np.abs(q - np.round(q)) <= 1e-9 * np.abs(q)):
            return u
    return None

def adjusted(w, wr, rho):
    u = unit(np.r_[w, wr.ravel()])
    pos = w > 0
    ok = np.zeros(wr.shape, bool)
    for t in (rho, 2 - rho):
        d = np.abs(wr - t * w[:, None])
        ok |= d <= (u / 2) * (1 + t) if u is not None else d <= 1e-9 * t * w[:, None]
    return bool((~ok[pos]).any()), u

rho, R, G, per = 0.5, 16, 32, 20
rng = np.random.default_rng(3)
H = np.where(rng.random((G, R)) < 0.5, 2 - rho, rho)          # PSU x replicate factor
psu = np.repeat(np.arange(G), per)
def fay(median, digits, scale_one=False, sd=0.6):
    w = rng.lognormal(np.log(median), sd, size=psu.size)
    f = H[psu].copy()
    if scale_one:
        f[psu == 0, 0] *= 0.6
    wr = f * w[:, None]
    return np.round(w, digits), np.round(wr, digits)

for label, args in [("median 500, integer", (500, 0)), ("median 5000, 2 dp", (5000, 2)),
                    ("median 50, integer", (50, 0)), ("median 500, integer, one PSU x0.6", (500, 0, True))]:
    w, wr = fay(*args)
    print(f"{label:36s} adjusted={adjusted(w, wr, rho)[0]} u={adjusted(w, wr, rho)[1]}")
w = rng.lognormal(np.log(500), 0.6, size=psu.size); wr = H[psu] * w[:, None]
print(f"{'unrounded floats, median 500':36s} adjusted={adjusted(w, wr, rho)[0]} u={adjusted(w, wr, rho)[1]}")

# Part 2: small weights. Each PSU's rows must share one m > 1 pattern.
for median, sd in ((500, 0.6), (5, 0.6), (2, 1.0)):
    w, wr = fay(median, 0, sd=sd)
    pos = w > 0
    up = wr[pos] > w[pos][:, None]
    split = sum(len({tuple(r) for r in up[psu[pos] == g]}) > 1 for g in range(G))
    adj, u = adjusted(w, wr, rho)
    print(f"integer weights median {median} sd {sd}: min w {w[pos].min():.0f}, adjusted={adj}, "
          f"PSUs whose rows split the m>1 pattern: {split} of {G}")

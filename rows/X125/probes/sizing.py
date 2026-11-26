"""Family-wise pass probability of the X125 gated cells, by replication count."""
import numpy as np
from scipy.stats import norm, binom, beta
from design_calc import laws
from vi_law2 import oracle

Z99 = norm.ppf(0.995)
def cp_interval(k, R, conf=0.99):
    a = (1 - conf) / 2
    lo = np.where(k > 0, beta.ppf(a, k, R - k + 1), 0.0)
    hi = np.where(k < R, beta.ppf(1 - a, k + 1, R - k), 1.0)
    return lo, hi
def p_binary_ceiling(p, R, ceiling):
    k = np.arange(R + 1); _, hi = cp_interval(k, R)
    return binom.pmf(k[hi <= ceiling], R, p).sum()
def p_binary_band(p, R, lo_b, hi_b):
    k = np.arange(R + 1); lo, hi = cp_interval(k, R)
    ok = (lo >= lo_b) & (hi <= hi_b)
    return binom.pmf(k[ok], R, p).sum()
def p_binary_floor(p, R, floor):
    k = np.arange(R + 1); lo, _ = cp_interval(k, R)
    return binom.pmf(k[lo >= floor], R, p).sum()
def p_mean_ceiling(mu, sd, R, ceiling):
    s = sd / np.sqrt(R); return norm.cdf((ceiling - Z99 * s - mu) / s)
def p_mean_band(mu, sd, R, lo_b, hi_b):
    s = sd / np.sqrt(R)
    return max(0.0, norm.cdf((hi_b - Z99 * s - mu) / s) - norm.cdf((lo_b + Z99 * s - mu) / s))

DELTA = 0.5  # FDR margin as a share of q
INDEPENDENT = ("independent_null", "independent_mixed")
DEPENDENT = ("negative_pairs_null", "positive_pairs_null", "nulls_beside_signals")

def planning(n=2000):
    out = {}
    for name, law in laws().items():
        psi, cov, _ = law.exact()
        sd = np.sqrt(np.diag(cov)); Rm = cov / np.outer(sd, sd); mu = psi / (sd / np.sqrt(n))
        rng = np.random.default_rng(1); Zs = rng.multivariate_normal(mu, Rm, size=400_000)
        pv = 2 * norm.sf(np.abs(Zs)); null = np.abs(psi) < 1e-12
        from vi_law2 import bh
        d = {}
        for q in (0.05, 0.10):
            rej = bh(pv, q); V = rej[:, null].sum(1); Rn = rej.sum(1)
            fdp = np.where(Rn > 0, V / np.maximum(Rn, 1), 0.0)
            d[q] = dict(fdr=fdp.mean(), sd=fdp.std(), m0=null.sum(), power=rej[:, ~null].mean(0), binary=bool(null.all()))
        out[name] = (law.names, null, d)
    return out

def family(R, plan, coverage, outcome="A", power_rows=None):
    probs = {}
    for name, (names, null, d) in plan.items():
        for q, v in d.items():
            ceiling = q * (1 + DELTA)
            gated = outcome == "A" or name in INDEPENDENT
            if gated:
                if v["binary"]:
                    probs[f"fdr_ceiling/{name}/{q}"] = p_binary_ceiling(v["fdr"], R, ceiling)
                else:
                    probs[f"fdr_ceiling/{name}/{q}"] = p_mean_ceiling(v["fdr"], v["sd"], R, ceiling)
            if name in INDEPENDENT:
                target = q * v["m0"] / len(names); lo_b, hi_b = target - DELTA * q, target + DELTA * q
                if v["binary"]:
                    probs[f"fdr_band/{name}/{q}"] = p_binary_band(v["fdr"], R, lo_b, hi_b)
                else:
                    probs[f"fdr_band/{name}/{q}"] = p_mean_band(v["fdr"], v["sd"], R, lo_b, hi_b)
            if q == 0.05:
                for key, pw in zip([k for k, nl in zip(names, null) if not nl], v["power"]):
                    if pw >= 0.9:
                        probs[f"power/{name}/{key}"] = p_binary_floor(pw, R, 0.80)
        for key in names:
            if name in INDEPENDENT:
                probs[f"coverage/{name}/{key}"] = p_binary_band(coverage, R, 0.92, 0.98)
            else:
                probs[f"coverage_floor/{name}/{key}"] = p_binary_floor(coverage, R, 0.90)
    return probs

if __name__ == "__main__":
    plan = planning()
    for name, (names, null, d) in plan.items():
        print(name, {q: (round(v["fdr"], 4), round(v["sd"], 3)) for q, v in d.items()}, "power", np.round(d[0.05]["power"], 3).tolist())
    for outcome in ("A", "B"):
        for cov in (0.95, 0.945, 0.94):
            line = []
            for R in range(1200, 4001, 400):
                pr = family(R, plan, cov, outcome)
                line.append(f"{R}:{np.prod(list(pr.values())):.3f}")
            print(f"outcome {outcome} coverage {cov} cells {len(pr)}:", " ".join(line))
    pr = family(2000, plan, 0.945, "A")
    worst = sorted(pr.items(), key=lambda kv: kv[1])[:8]
    print("worst cells at 2400/0.945:", [(k, round(v, 4)) for k, v in worst])

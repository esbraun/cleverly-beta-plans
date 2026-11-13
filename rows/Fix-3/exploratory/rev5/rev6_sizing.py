"""Rev 6 sizing of study 2 (review 5, B2): coverage legs on the guide's R, tail clause on 4,000.

Design (plan rev 6, 9.5): each gated cell draws R = 4,000 replicates.  The 5.1 coverage legs read the
first R_LEGS = 2,000 (the guide's smallest multiple of 400 with family pass >= 0.95, review 5); the
tail clause (each one-sided miss count over the shown fits has 99% CP lower bound <= TAIL), the width
clause, the witnesses and the paired gains read all 4,000.  TAIL = 0.040: halfway between the nominal
0.025 and the 0.055 one-sided rate that study 1 refuted (H1 0.055, H2 0.0546, lognormal 0.6 0.055).

A cell's pass probability is reported as P(legs on 2,000) x P(tails on 4,000).  Both events are
decreasing in the misses, and the 2,000 are a subset of the 4,000, so they are positively associated
and the product is a lower bound [derivation].  For the trade with the two single-R designs the
script prints, for three failure patterns, the probability that at least one clause of one cell
fires, by exact sums for the single-R designs and with the same association bound for the split one.
Usage: python rev6_sizing.py
"""
import numpy as np
from scipy import stats
from scipy.stats import binom, poisson

TAIL = 0.040
R_LEGS, R_TAIL = 2000, 4000


def cp_lo(k, n):
    k = np.asarray(k)
    return np.where(k > 0, stats.beta.ppf(.005, np.maximum(k, 1), np.maximum(n - k + 1, 1)), 0.0)


def cp_hi(k, n):
    k = np.asarray(k)
    return np.where(k < n, stats.beta.ppf(.995, k + 1, np.maximum(n - k, 1)), 1.0)


def max_tail(n):
    ks = np.arange(n + 1)
    return ks[cp_lo(ks, n) <= TAIL].max()


def legs(cov, w, R):
    """P(lower leg over R with withheld as misses, and upper leg over shown fits)."""
    ks = np.arange(R + 1); cmin = ks[cp_lo(ks, R) >= .92].min()
    S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-12
    tot = 0.0
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(cmin, s + 1); C = C[cp_hi(C, s) <= .98]
        tot += ps * binom.pmf(C, s, cov).sum()
    return tot


def tails(below, above, w, R):
    """P(both one-sided counts over the shown fits pass the tail clause); counts ~ independent-ish
    binomials over S; exact via the multinomial split given S."""
    S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-12
    tot = 0.0
    for s, ps in zip(S[keep], pS[keep]):
        mt = max_tail(s)
        b = np.arange(mt + 1)
        pb = binom.pmf(b, s, below)
        # above | below = b ~ Bin(s - b, above / (1 - below))
        pa = binom.cdf(mt, s - b, above / (1 - below))
        tot += ps * np.sum(pb * pa)
    return tot


def joint_single(cov, below, above, w, R):
    """Exact P(legs and tails pass) when both read the same R (rev 5's design)."""
    ks = np.arange(R + 1); cmin = ks[cp_lo(ks, R) >= .92].min()
    S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-12
    tot = 0.0
    pbt = below / (below + above)
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(cmin, s + 1); C = C[cp_hi(C, s) <= .98]
        mt = max_tail(s); miss = s - C
        lo = np.maximum(miss - mt, 0); hi = np.minimum(miss, mt)
        pt = np.where(hi >= lo, binom.cdf(hi, miss, pbt) - binom.cdf(lo - 1, miss, pbt), 0.0)
        tot += ps * np.sum(binom.pmf(C, s, cov) * pt)
    return tot


def split(cov, below, above, w):
    return legs(cov, w, R_LEGS) * tails(below, above, w, R_TAIL)


def gain_power(b_rate, c_rate, n=R_TAIL):
    lam_b, lam_c = b_rate * n, c_rate * n
    bs = np.arange(int(lam_b + 10 * np.sqrt(lam_b) + 20)); cs = np.arange(int(lam_c + 10 * np.sqrt(lam_c) + 20))
    tot = 0.0
    for c in cs:
        pc = poisson.pmf(c, lam_c)
        if pc < 1e-14:
            continue
        lb = np.where(bs > 0, stats.beta.ppf(.005, np.maximum(bs, 1), c + 1), 0.0)
        tot += pc * poisson.pmf(bs, lam_b)[lb > 0.5].sum()
    return tot


def tail_fire(rate, R=R_TAIL, w=0.0):
    S = int(round(R * (1 - w)))
    return binom.sf(max_tail(S), S, rate)


GATED = {
    "d1_ey1": (1.12e-3, None), "d1_ate": (1.12e-3, None), "d2_ey0": (6.07e-5, None),
    "d2_ate": (6.07e-5, None), "c1_ey1": (0.0, None), "c1_ate": (0.0, None), "c2_ey1": (0.0, None),
    "c3_ey1": (0.0, None), "c3_ate": (0.0, None),
    "ho_sparse_treat_ate": (1.9e-4, (0.9567, 0.0317, 0.0117)),
    "ho_hurdle_ey1": (1.6e-3, (0.9443, 0.0390, 0.0167)),
    "lognormal06_ey1": (0.0, (0.9503, 0.0377, 0.0120)),
}

if __name__ == "__main__":
    print(f"TAIL = {TAIL}; largest passing one-sided count: {max_tail(R_TAIL)} of {R_TAIL} "
          f"({max_tail(R_TAIL) / R_TAIL:.4f}); {max_tail(2000)} of 2000 ({max_tail(2000) / 2000:.4f})")
    print("\nper gated cell (split design: legs on 2,000, tails on 4,000); lower bound on the pass probability")
    pc_all = pp_all = 1.0
    for k, (w, pred) in GATED.items():
        pc = split(0.95, 0.025, 0.025, w)
        pp = pc
        if pred:
            cov, b, a = pred; tot = cov + b + a
            pp = split(cov / tot, b / tot, a / tot, w)
        pc_all *= pc; pp_all *= pp
        print(f"  {k:20s} w={w:.2e}  calibration {pc:.5f}  predicted {pp:.5f}")
    g = gain_power(0.0483, 0.0213) * gain_power(0.0190, 0.0) * gain_power(0.0133, 0.0)
    print(f"gains product {g:.5f}")
    print(f"FAMILY at perfect calibration (12 cells, gains at owner-law rates): >= {pc_all * g:.4f}")
    print(f"designed chance of no red row (owner cells at predicted readings): >= {pp_all * g:.4f}")

    print("\ntrade: P(the cell's clauses fire) for three failure patterns (cov, below, above), w = 0")
    pats = {"refuted one-sided (0.930, 0.055, 0.015)": (0.930, 0.055, 0.015),
            "half-repaired (0.940, 0.045, 0.015)": (0.940, 0.045, 0.015),
            "symmetric shortfall (0.930, 0.035, 0.035)": (0.930, 0.035, 0.035)}
    for name, (c, b, a) in pats.items():
        f2 = 1 - joint_single(c, b, a, 0.0, 2000)
        f4 = 1 - joint_single(c, b, a, 0.0, 4000)
        fs = 1 - legs(c, 0.0, 2000) * tails(b, a, 0.0, 4000)   # association: fire prob <= this
        print(f"  {name:44s} R=2000 {f2:.4f}   R=4000 {f4:.4f}   split <= {fs:.4f}"
              f" (legs alone on 2,000 {1 - legs(c, 0.0, 2000):.4f}, tails alone on 4,000 {1 - tails(b, a, 0.0, 4000):.4f})")
    print("\nfamily at calibration under the single-R designs:")
    for R in (2000, 4000):
        p = np.prod([joint_single(0.95, 0.025, 0.025, w, R) for w, _ in GATED.values()])
        print(f"  R = {R}: {p:.4f}")
    print("\ntail clause alone, firing probability at a true one-sided rate (R = 4,000 | 2,000):")
    for r in (0.030, 0.035, 0.040, 0.045, 0.050, 0.055, 0.058):
        print(f"  {r:.3f}: {tail_fire(r):.4f} | {tail_fire(r, 2000):.4f}")
    print("\nwitness power (heavy tail must fail the tail clause on 4,000):")
    print(f"  sign_flip_witness (0.0581, w 1.6e-3): {tail_fire(0.0581, w=1.6e-3):.5f}")
    print(f"  mover_swap_witness (0.1123, w 1.9e-4): {tail_fire(0.1123, w=1.9e-4):.5f}")

    # width clause (plan 9.6): fires when the 99% bootstrap upper bound of the mean width ratio over
    # the capped t exceeds 1.08 on c3_ey1 or c3_ate.  Per-fit ratio SD from width_predict.py's law of
    # a_hat (normal approximation): 0.037 on c3_ey1, 0.030 on c3_ate; SE over 4,000 fits.
    print("\nwidth clause on C3 (threshold 1.08; normal approximation for the mean ratio):")
    for nm, pred, sdf in (("c3_ey1", 1.049, 0.037), ("c3_ate", 1.039, 0.030)):
        se = sdf / np.sqrt(R_TAIL)
        fire = stats.norm.sf((1.08 - 2.576 * se - pred) / se)
        print(f"  {nm}: predicted ratio {pred:.3f}, SE {se:.4f}; P(fire) at the prediction {fire:.2e}; "
              f"fires with probability 0.5 at a true ratio of {1.08 - 2.576 * se:.4f}")

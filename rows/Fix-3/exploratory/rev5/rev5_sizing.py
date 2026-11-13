"""Rev 5 sizing of the PR 3 study (plan rev 5, section 9.7).  Exact multinomial pass probabilities.

A gated cell passes when (i) the 5.1 legs hold: withheld-as-miss coverage over R has 99%
Clopper-Pearson lower bound >= 0.92, and shown-only coverage over S has 99% CP upper bound <= 0.98;
and (ii) the tail clause holds: each one-sided miss count over S (interval entirely below the truth,
entirely above it) has 99% CP lower bound <= 0.0375 (1.5 times the nominal 0.025).
S ~ Binomial(R, 1 - w), w the cell's exact withheld share (rev5_design.out); given S the shown fits
split multinomially into (covered, below, above).  The pass probability is summed exactly over
covered counts and the binomial split of the misses.

Paired gains: exact conditional 99.5% one-sided lower bound of b / (b + c) above 1/2; b, c Poisson
at the rates read on the owner laws (witness_inputs.out, diagnosis laws).  Witness power: the
probability that the mutation's heavy tail fails the tail clause, at its diagnosis-law rate.
Usage: python rev5_sizing.py
"""
import numpy as np
from scipy import stats
from scipy.stats import binom, poisson

R = 4000
TAIL = 0.0375


def cp_lo(k, n):
    k = np.asarray(k)
    return np.where(k > 0, stats.beta.ppf(.005, np.maximum(k, 1), np.maximum(n - k + 1, 1)), 0.0)


def cp_hi(k, n):
    k = np.asarray(k)
    return np.where(k < n, stats.beta.ppf(.995, k + 1, np.maximum(n - k, 1)), 1.0)


def max_tail_count(n):
    """Largest one-sided miss count over n shown fits that passes the tail clause."""
    ks = np.arange(n + 1)
    ok = ks[cp_lo(ks, n) <= TAIL]
    return ok.max()


def cell(cov, below, above, w=0.0, R=R, tails=True):
    """P(the cell passes), at shown-fit probabilities (cov, below, above) summing to 1."""
    assert abs(cov + below + above - 1) < 1e-9
    ks = np.arange(R + 1)
    cmin = ks[cp_lo(ks, R) >= .92].min()
    S = np.arange(R + 1); pS = binom.pmf(S, R, 1 - w); keep = pS > 1e-12
    tot = 0.0
    pb = below / (below + above) if below + above > 0 else 0.5
    for s, ps in zip(S[keep], pS[keep]):
        C = np.arange(cmin, s + 1)
        C = C[cp_hi(C, s) <= .98]
        if C.size == 0:
            continue
        pc = binom.pmf(C, s, cov)
        if not tails:
            tot += ps * pc.sum(); continue
        mt = max_tail_count(s)
        miss = s - C
        # below ~ Bin(miss, pb); need below <= mt and miss - below <= mt
        lo = np.maximum(miss - mt, 0); hi = np.minimum(miss, mt)
        pt = np.where(hi >= lo, binom.cdf(hi, miss, pb) - binom.cdf(lo - 1, miss, pb), 0.0)
        tot += ps * np.sum(pc * pt)
    return tot


def gain_power(b_rate, c_rate, n=R, reps=None):
    """P(exact conditional 99.5% lower bound of b/(b+c) > 1/2), b, c Poisson at per-fit rates."""
    lam_b, lam_c = b_rate * n, c_rate * n
    bs = np.arange(int(lam_b + 10 * np.sqrt(lam_b) + 20))
    cs = np.arange(int(lam_c + 10 * np.sqrt(lam_c) + 20))
    tot = 0.0
    for c in cs:
        pc = poisson.pmf(c, lam_c)
        if pc < 1e-14:
            continue
        lb = np.where(bs > 0, stats.beta.ppf(.005, np.maximum(bs, 1), c + 1), 0.0)
        tot += pc * poisson.pmf(bs, lam_b)[lb > 0.5].sum()
    return tot


def tail_fire(rate, w=0.0):
    """P(the tail clause fails) for one tail at the given rate over S shown fits."""
    S = R if w == 0 else int(round(R * (1 - w)))
    mt = max_tail_count(S)
    return binom.sf(mt, S, rate)


GATED = {
    # name: (withheld share, predicted (cov, below, above) or None for perfect calibration, role)
    "d1_ey1":              (1.12e-3, None, "held-out: shipped means rule (range-logit) near 0"),
    "d1_ate":              (1.12e-3, None, "held-out: MOVER, near-bound arm 80% of variance"),
    "d2_ey0":              (6.07e-5, None, "held-out: shipped means rule near 1"),
    "d2_ate":              (6.07e-5, None, "held-out: MOVER, near-bound arm 84% of variance"),
    "c1_ey1":              (0.0, None, "held-out: skew-widened t, right skew"),
    "c1_ate":              (0.0, None, "held-out: skew-widened t, right skew"),
    "c2_ey1":              (0.0, None, "held-out: skew-widened t, left skew"),
    "c3_ey1":              (0.0, None, "held-out: skew-widened t, symmetric control"),
    "c3_ate":              (0.0, None, "held-out: skew-widened t, symmetric control"),
    "ho_sparse_treat_ate": (1.9e-4, (0.9567, 0.0317, 0.0117), "owner law (diagnosis): MOVER"),
    "ho_hurdle_ey1":       (1.6e-3, (0.9443, 0.0390, 0.0167), "owner law (diagnosis): skew-widened t"),
    "lognormal06_ey1":     (0.0, (0.9503, 0.0377, 0.0120), "owner law (diagnosis): skew-widened t"),
}

if __name__ == "__main__":
    print(f"R = {R}; tail clause: 99% CP lower bound of each one-sided miss rate <= {TAIL}; "
          f"largest passing one-sided count at S = R: {max_tail_count(R)} ({max_tail_count(R) / R:.4f})")
    prod_cal = prod_pred = 1.0
    print("\nper gated cell: pass at perfect calibration (0.95, 0.025, 0.025) | at the predicted reading")
    for k, (w, pred, role) in GATED.items():
        pc = cell(0.95, 0.025, 0.025, w)
        pp = pc
        if pred:
            # predicted readings count withheld fits as misses; convert to shown-fit probabilities
            cov, b, a = pred
            tot = cov + b + a
            pp = cell(cov / tot, b / tot, a / tot, w)
        prod_cal *= pc; prod_pred *= pp
        print(f"  {k:20s} w={w:.2e}  cal {pc:.5f}  pred {('%.4f/%.4f/%.4f' % pred) if pred else '        n/a        '} -> {pp:.5f}   {role}")
    print(f"12 gated cells: product at calibration {prod_cal:.4f}; with owner cells at predicted readings {prod_pred:.4f}")
    legs_only = np.prod([cell(0.95, 0.025, 0.025, w, tails=False) for w, _, _ in GATED.values()])
    print(f"(legs only, no tail clause, at calibration: {legs_only:.4f})")

    g1 = gain_power(0.0483, 0.0213)
    g2 = gain_power(0.0190, 0.0)
    g3 = gain_power(0.0133, 0.0)
    print(f"\npaired gains (owner closure): ho_sparse_treat_ate MOVER vs identity normal (b 48.3, c 21.3 per 1000): {g1:.5f}")
    print(f"  ho_hurdle_ey1 skew-widened vs moment t (b 19.0, c 0 by nesting): {g2:.5f}")
    print(f"  lognormal06_ey1 skew-widened vs moment t (b 13.3, c 0): {g3:.5f}")
    print(f"  smallest b-rate with power 0.99 when c = 0: "
          f"{min(r for r in np.arange(0.0005, 0.01, 0.0001) if gain_power(r, 0.0) >= 0.99):.4f} per fit")
    fam_cal = prod_cal * g1 * g2 * g3
    fam_pred = prod_pred * g1 * g2 * g3
    print(f"\nFAMILY pass probability, perfect calibration on every gated cell, gains at owner-law rates: {fam_cal:.4f}")
    print(f"designed chance of no red row with owner cells at their predicted readings: {fam_pred:.4f}")

    print("\nwitness power (the mutation must fail its tail clause):")
    print(f"  sign_flip_witness on ho_hurdle_ey1 (heavy tail 0.0581): {tail_fire(0.0581, 1.6e-3):.5f}")
    print(f"  mover_swap_witness on ho_sparse_treat_ate (heavy tail 0.1123): {tail_fire(0.1123, 1.9e-4):.5f}")
    print("\nfalse fire of a falsifier's tail clause at a true tail of:")
    for r in (0.025, 0.030, 0.035, 0.040, 0.045, 0.050, 0.058):
        print(f"  {r:.3f}: P(fire) = {tail_fire(r):.4f}")
    print("\nR sensitivity of the family at calibration (gated cells only):")
    for RR in (2000, 3000):
        p = np.prod([cell(0.95, 0.025, 0.025, w, R=RR) for w, _, _ in GATED.values()])
        print(f"  R = {RR}: {p:.4f}")

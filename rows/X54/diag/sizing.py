"""X54 plan rev 1, section 5: exact pass probabilities used to size the study cells.

Run: python rows/X54/diag/sizing.py  (numpy and scipy only; under a minute).
"""
import numpy as np
from scipy import stats

CONF = 0.99
TAIL = (1 - CONF) / 2


def cp_lower(k, n):
    return np.where(k > 0, stats.beta.ppf(TAIL, k, n - k + 1), 0.0)


def cp_upper(k, n):
    return np.where(k < n, stats.beta.ppf(1 - TAIL, k + 1, n - k), 1.0)


def lower_leg_pass(coverage, withheld, R, floor=0.92):
    """P(99% CP lower end of shown-and-covered / R >= floor); withheld and lost fits are misses."""
    k = np.arange(R + 1)
    p = coverage * (1 - withheld)
    return float(stats.binom.pmf(k, R, p)[cp_lower(k, R) >= floor].sum())


def two_leg_pass(coverage, withheld, R, low=0.92, high=0.98):
    """Lower leg as above and shown-only 99% upper end <= high (Fix-3's rule)."""
    floor_k = np.arange(R + 1)[cp_lower(np.arange(R + 1), R) >= low].min()
    total = 0.0
    shown = np.arange(R + 1)
    w = stats.binom.pmf(shown, R, 1 - withheld)
    for s, ws in zip(shown[w > 1e-12], w[w > 1e-12]):
        c = np.arange(s + 1)
        m = stats.binom.pmf(c, s, coverage)
        total += ws * m[(c >= floor_k) & (cp_upper(c, s) <= high)].sum()
    return float(total)


def variance_ratio_pass(k_df, kurt, R, band=(0.93**2, 1.07**2), sims=4000, seed=1):
    """P(99% interval of mean(se^2)/var(psi) inside band) at a calibrated variance estimator.

    psi ~ t-like: normal numerator; se^2 = sigma^2 * chi2_k/k inflated by cluster-total kurtosis
    (relative variance 2/k + kurt/J approximated through an effective df).  Percentile interval
    from the delta method: log ratio SE^2 = relvar(se^2)/R + (2 + 0)/R.
    """
    rng = np.random.default_rng(seed)
    k_eff = 1.0 / (1.0 / k_df + kurt / 2.0)  # 2/k_eff = 2/k + kurt
    z = stats.norm.ppf(1 - TAIL)
    ok = 0
    for _ in range(sims):
        psi = rng.standard_normal(R)
        s2 = rng.chisquare(k_eff, R) / k_eff
        ratio = s2.mean() / psi.var(ddof=1)
        se_log = np.sqrt(s2.var(ddof=1) / s2.mean() ** 2 / R + 2.0 / (R - 1))
        lo, hi = ratio * np.exp(-z * se_log), ratio * np.exp(z * se_log)
        ok += band[0] <= lo and hi <= band[1]
    return ok / sims


def jensen(k):
    from scipy.special import gammaln
    return float(np.sqrt(2.0 / k) * np.exp(gammaln((k + 1) / 2) - gammaln(k / 2)))


if __name__ == "__main__":
    print("Lower leg (withheld and lost as misses), floor 0.92, conditional coverage 0.95")
    for R in (4000, 6000, 8000):
        row = [f"{lower_leg_pass(0.95, w, R):.3f}" for w in (0.0, 0.005, 0.01, 0.015, 0.02)]
        print(f"  R={R}: w=0,0.5%,1%,1.5%,2% ->", row)
    print("Lower leg at conditional coverage 0.94, w=0 and 0.5%")
    for R in (4000, 6000, 8000):
        print(f"  R={R}:", f"{lower_leg_pass(0.94, 0.0, R):.3f}", f"{lower_leg_pass(0.94, 0.005, R):.3f}")
    print("Two-leg (Fix-3) at coverage 0.95, w=0:", {R: round(two_leg_pass(0.95, 0.0, R), 3) for R in (2400, 4000)})
    print("Jensen factor E sqrt(chi2_k/k):", {k: round(jensen(k), 4) for k in (2, 3, 5, 7, 15, 25)})
    print("Variance-ratio band [0.8649, 1.1449] pass probability, calibrated, R=4000")
    for k in (5, 15, 25):
        for kurt in (0.0, 0.5):
            print(f"  k={k} excess-kurtosis-term={kurt}:", variance_ratio_pass(k, kurt, 4000, sims=1500))


def family_floor_table():
    """The few-cluster positive gate with withheld and lost fits as misses (floor 0.90)."""
    print("Floor gate: 99% CP lower end of (shown and covered)/R >= 0.90")
    for R in (4000, 6000):
        for cov in (0.95, 0.94, 0.93):
            row = [f"{lower_leg_pass(cov, w, R, floor=0.90):.3f}" for w in (0.0, 0.01, 0.025, 0.04, 0.05)]
            print(f"  R={R} conditional coverage {cov}: w=0,1%,2.5%,4%,5% ->", row)


def control_power(paired=0.76, sd_unit=0.20, R=4000, ceiling=0.80):
    """Approximate power of the paired IID/cluster clause: P(99% upper end < ceiling)."""
    from scipy import stats as st
    se = sd_unit / np.sqrt(R)
    z = st.norm.ppf(1 - TAIL)
    return float(st.norm.cdf((ceiling - z * se - paired) / se))


if __name__ == "__main__":
    family_floor_table()
    print("paired-ratio clause pass at 0.76 / 0.78, R=4000:", round(control_power(0.76), 3), round(control_power(0.78), 3))


# ---------------------------------------------------------------------------------------------
# Rev 2 additions (plan review 1: M3, M5, B3, m10, B1/m4).  Run: python sizing.py rev2
# ---------------------------------------------------------------------------------------------


def g1_pass(all_draw, R, floor=0.90):
    """P(99% CP lower end of covered/R >= floor) at an all-draw (shown and covered) rate."""
    k = np.arange(R + 1)
    return float(stats.binom.pmf(k, R, all_draw)[cp_lower(k, R) >= floor].sum())


def band_pass(cov, R, low=0.92, high=0.98):
    """P(exact 99% coverage interval inside [low, high]) at true coverage cov over R shown fits."""
    k = np.arange(R + 1)
    ok = (cp_lower(k, R) >= low) & (cp_upper(k, R) <= high)
    return float(stats.binom.pmf(k, R, cov)[ok].sum())


def family_pass(cells):
    """Probability that every cell passes, cells independent (disjoint draws per law and count)."""
    return float(np.prod(cells))


def variance_ratio_sim(k_df, kurt_se, R, kurt_psi=0.0, true_ratio=1.0, band=(0.93**2, 1.07**2),
                       sims=1500, seed=1, one_sided=False):
    """Returns (P(interval inside band) or P(lower end >= band[0]) if one_sided, P(upper end < band[0])).

    psi has excess kurtosis kurt_psi (scaled Student t), se^2 has relative variance 2/k + kurt_se.
    The log-ratio SE uses the sample kurtosis of psi, which rev 1 set to the normal value (m10).
    The second probability is the must-fail power of a variance deflated to true_ratio.
    """
    rng = np.random.default_rng(seed)
    k_eff = 1.0 / (1.0 / k_df + kurt_se / 2.0)
    nu = None if kurt_psi <= 0 else 4.0 + 6.0 / kurt_psi
    z = stats.norm.ppf(1 - TAIL)
    inside = below = 0
    for _ in range(sims):
        if nu is None:
            psi = rng.standard_normal(R)
        else:
            psi = rng.standard_t(nu, R) / np.sqrt(nu / (nu - 2.0))
        s2 = true_ratio * rng.chisquare(k_eff, R) / k_eff
        v = psi.var(ddof=1)
        ratio = s2.mean() / v
        ex = stats.kurtosis(psi)  # excess
        se_log = np.sqrt(s2.var(ddof=1) / s2.mean() ** 2 / R + (2.0 + ex) / (R - 1))
        lo, hi = ratio * np.exp(-z * se_log), ratio * np.exp(z * se_log)
        inside += (lo >= band[0]) if one_sided else (band[0] <= lo and hi <= band[1])
        below += hi < band[0]
    return inside / sims, below / sims


def paired_noninferiority(diff, discord, R, margin=-0.02):
    """P(99% lower end of the paired coverage difference > margin); normal approximation.

    diff = cov(default) - cov(glm); discord = share of draws covered by exactly one arm.
    """
    sd = np.sqrt(discord - diff**2)
    se = sd / np.sqrt(R)
    z = stats.norm.ppf(1 - TAIL)
    return float(stats.norm.cdf((diff - margin - z * se) / se))


def si_design(n, follow=(0.5, 0.5, 0.25), haz=(0.03, 0.03, 0.05, 0.07), treat_before=(1, 3, 4)):
    """Rev 2 S-i feasibility (no W): exact flag probability of each node and node shares of the
    Greenwood variance of the horizon-4 risk under one static regimen.

    Followers at node t ~ Bin(n, p_t) with p_t = prod(follow before t) * S(t-1); a node is flagged
    when none of its followers has the event: E[(1-h)^M] = (1 - p h)^n.
    """
    p_follow, surv, flags, var_terms = 1.0, 1.0, [], []
    fi = iter(follow)
    for t, h in enumerate(haz, start=1):
        if t in treat_before:
            p_follow *= next(fi)
        p = p_follow * surv
        flags.append((1 - p * h) ** n)
        var_terms.append(h / ((1 - h) * n * p))
        surv *= 1 - h
    share = np.array(var_terms) / sum(var_terms)
    return np.array(flags), share


def rev2():
    print("M5/M6: G1 pass by all-draw coverage (floor 0.90)")
    for R in (4000, 4800, 6000):
        print(f"  R={R}:", {c: round(g1_pass(c, R), 4) for c in (0.912, 0.915, 0.92, 0.925, 0.93, 0.935, 0.94)})
    print("M5: family product of G1 over n cells, every cell at all-draw coverage c")
    for c in (0.925, 0.93, 0.935, 0.94):
        for R in (4000, 6000):
            row = {n: round(family_pass([g1_pass(c, R)] * n), 3) for n in (8, 16, 22, 38)}
            print(f"  c={c} R={R}:", row)
    print("M3: part (c) at R=2000, band [0.92,0.98] and G1")
    print("  band:", {c: round(band_pass(c, 2000), 3) for c in (0.94, 0.95, 0.96, 0.965, 0.97)})
    print("  G1:  ", {c: round(g1_pass(c, 2000), 3) for c in (0.925, 0.93, 0.935, 0.94)})
    print("B3: S-h variance ratio, one-sided lower end >= 0.8649, R=3000 (k = J-2)")
    for k in (8, 18, 38):
        for ku in (0.5, 2.0):
            ok, _ = variance_ratio_sim(k, ku, 3000, kurt_psi=1.0, one_sided=True, sims=1000)
            print(f"  k={k} kurt_se={ku} kurt_psi=1: {ok:.3f}")
    print("  must-see: true variance ratio 0.90 (SE ratio 0.95, ~1-2 pt under-coverage) passes w.p.",
          variance_ratio_sim(18, 0.5, 3000, kurt_psi=1.0, true_ratio=0.90, one_sided=True, sims=1000)[0])
    print("  must-see: true variance ratio 0.80 passes w.p.",
          variance_ratio_sim(18, 0.5, 3000, kurt_psi=1.0, true_ratio=0.80, one_sided=True, sims=1000)[0])
    print("B3: paired non-inferiority vs glm_reference, margin -0.02, R=3000")
    for d in (0.0, -0.005, -0.01, -0.03):
        print(f"  diff={d}:", {q: round(paired_noninferiority(d, q, 3000), 3) for q in (0.03, 0.06, 0.10)})
    print("m10: S-e variance-ratio band at k=2 with psi kurtosis; deflated control (ratio 0.7225) power")
    for R in (4000, 6000, 8000):
        for ku, kp in ((0.5, 0.0), (2.0, 0.0), (2.0, 1.0), (0.5, 1.0)):
            ok, _ = variance_ratio_sim(2, ku, R, kurt_psi=kp, sims=1000)
            _, fail = variance_ratio_sim(2, ku, R, kurt_psi=kp, true_ratio=0.7225, sims=1000, seed=2)
            print(f"  R={R} k=2 kurt_se={ku} kurt_psi={kp}: pass {ok:.3f}  deflated-control fails {fail:.3f}")
    for k in (5, 25):
        ok, _ = variance_ratio_sim(k, 2.0, 4000, kurt_psi=1.0, sims=1000)
        _, fail = variance_ratio_sim(k, 2.0, 4000, kurt_psi=1.0, true_ratio=0.7225, sims=1000, seed=2)
        print(f"  R=4000 k={k} kurt_se=2 kurt_psi=1: pass {ok:.3f}  deflated-control fails {fail:.3f}")
    print("B1/m4: S-i feasibility (follow 0.5, 0.5, 0.25 before nodes 1, 3, 4; hazards 0.03, 0.03, 0.05, 0.07)")
    for n in (100, 200, 400, 800):
        flags, share = si_design(n)
        print(f"  n={n}: flag probability by node {np.round(flags, 3)}; node shares {np.round(share, 3)}")


if __name__ == "__main__":
    import sys
    if "rev2" in sys.argv:
        rev2()


def rev2_sh_sizing():
    """S-h: R needed for the variance-ratio lower end and the paired non-inferiority (B3)."""
    print("B3 sizing: variance ratio one-sided (k=8, kurt_psi=1) and non-inferiority (diff 0)")
    for R in (3000, 4000, 5000, 6000):
        a = variance_ratio_sim(8, 2.0, R, kurt_psi=1.0, one_sided=True, sims=1000)[0]
        b = variance_ratio_sim(8, 0.5, R, kurt_psi=1.0, one_sided=True, sims=1000)[0]
        ni = {q: round(paired_noninferiority(0.0, q, R), 3) for q in (0.06, 0.10)}
        print(f"  R={R}: var-ratio pass kurt_se=0.5 {b:.3f}, kurt_se=2 {a:.3f}; non-inferiority {ni}")


# ---------------------------------------------------------------------------------------------
# Rev 3 additions (plan review 2: N2, N3, m4).  Run: python -c "import sizing; sizing.rev3()"
# ---------------------------------------------------------------------------------------------


def shown_lower_pass(cov, shown, floor=0.92):
    """P(exact 99% CP lower end of shown-only coverage >= floor) over `shown` shown fits (N3)."""
    k = np.arange(shown + 1)
    return float(stats.binom.pmf(k, shown, cov)[cp_lower(k, shown) >= floor].sum())


def predictive_g1(pilot_covered, pilot_n, R, floor=0.90, draws=4000, seed=3):
    """G1 pass probability integrated over a Jeffreys beta posterior of the all-draw rate (m4)."""
    rng = np.random.default_rng(seed)
    p = rng.beta(pilot_covered + 0.5, pilot_n - pilot_covered + 0.5, draws)
    k = np.arange(R + 1)
    ok = cp_lower(k, R) >= floor
    return float(np.mean([stats.binom.pmf(k, R, q)[ok].sum() for q in p[:400]]))


def rev3():
    print("N2: paired non-inferiority of (B) or (C) to (A), R=2000, margin -0.02 and -0.025")
    for margin in (-0.02, -0.025):
        for q in (0.01, 0.02, 0.04, 0.06):
            cell = paired_noninferiority(0.0, q, 2000, margin=margin)
            print(f"  margin={margin} discordant={q}: cell {cell:.4f}; family of 36 "
                  f"{family_pass([cell] * 36):.3f}; of 44 {family_pass([cell] * 44):.3f}")
        cell = paired_noninferiority(-0.005, 0.04, 2000, margin=margin)
        print(f"  margin={margin} diff=-0.005 discordant=0.04: cell {cell:.4f}; family of 36 {family_pass([cell] * 36):.3f}")
    print("N2 contrast: absolute G1 at R=2000, all-draw 0.93, family of 36:", round(family_pass([g1_pass(0.93, 2000)] * 36), 3))
    print("N3: S-h shown-only coverage 99% lower end >= 0.92, R=4000 shown fits")
    print("  ", {c: round(shown_lower_pass(c, 4000), 4) for c in (0.93, 0.935, 0.94, 0.945, 0.95)})
    print("m4: predictive vs plug-in G1 per cell, pilot 400 draws, R=4000")
    for kc in (370, 372, 376):
        pl = g1_pass(kc / 400, 4000)
        pr = predictive_g1(kc, 400, 4000)
        pr6 = predictive_g1(kc, 400, 6000)
        print(f"  pilot {kc}/400 ({kc/400:.3f}): plug-in {pl:.4f}, predictive R=4000 {pr:.4f}, R=6000 {pr6:.4f};"
              f" predictive family of 38 at R=4000 {pr**38:.3f}, R=6000 {pr6**38:.3f}")


def rev3_two_level():
    """N2 declared rule: pooled paired difference lower end > -0.01 and every cell > -0.03."""
    print("N2 two-level rule, R=2000 per cell")
    for q in (0.02, 0.04, 0.06, 0.08):
        cell = paired_noninferiority(0.0, q, 2000, margin=-0.03)
        pooled = paired_noninferiority(0.0, q, 2000 * 36, margin=-0.01)
        print(f"  discordant={q}: cell(-0.03) {cell:.4f}, family of 36 {family_pass([cell]*36):.3f}, of 44 {family_pass([cell]*44):.3f}; pooled(-0.01, 36 cells) {pooled:.4f}")
    for d in (-0.005, -0.01, -0.02):
        cell = paired_noninferiority(d, 0.04, 2000, margin=-0.03)
        pooled = paired_noninferiority(d, 0.04, 2000 * 36, margin=-0.01)
        print(f"  true diff {d}, discordant 0.04: cell {cell:.4f} family36 {family_pass([cell]*36):.3f}; pooled {pooled:.4f}")


# ---------------------------------------------------------------------------------------------
# Rev 3.1 additions (PR B pilot decisions).  Run: python -c "import sizing; sizing.rev31()"
# ---------------------------------------------------------------------------------------------


def si_held_design(haz, n, follow=0.5):
    """Held baseline treatment (the hazard path's reach), no W: node flag probabilities under one
    regimen and node 4's share of the efficient variance of the horizon-4 risk.

    Node t's term variance is S_4^2 h_t / ((1 - h_t) pi S_{t-1}) (boundary_node_laws.node_variances
    with pi constant over nodes); flagged = risk set non-empty and one value.
    """
    s, flags, before = 1.0, [], []
    for h in haz:
        p = follow * s
        q1, q0 = p * h, p * (1 - h)
        flags.append((1 - q1) ** n + (1 - q0) ** n - 2 * (1 - p) ** n)
        before.append(s)
        s *= 1 - h
    terms = np.array([s**2 * h / ((1 - h) * follow * b) for h, b in zip(haz, before)])
    return np.array(flags), float(terms[-1] / terms.sum()), 1 - s


def rev31():
    print("Identity: a node flagged (all zero) with probability f has about -ln f expected events")
    print("  ", {f: round(-np.log(f), 2) for f in (0.7, 0.5, 0.3, 0.25)})
    print("Held baseline treatment: grid early in (0.2..0.6), last in (0.01..0.08), n=200, follow 0.5")
    feasible = []
    for e in (0.2, 0.3, 0.4, 0.5, 0.6):
        for last in (0.01, 0.02, 0.03, 0.05, 0.08):
            flags, share, risk = si_held_design((e, e, e, last), 200)
            if flags[:3].max() <= 0.10 and 0.3 <= flags[3] <= 0.7:
                feasible.append((e, last, round(flags[3], 3), round(share, 3), round(risk, 3)))
    for row in feasible:
        print("   early, last, node-4 flag, node-4 share, risk:", row)
    print("  largest node-4 share over feasible points:", max(r[3] for r in feasible))
    chosen = min(feasible, key=lambda r: abs(r[2] - 0.5))
    print("  chosen (flag closest to 0.5):", chosen)
    for n in (100, 200, 400):
        flags, share, _ = si_held_design((chosen[0],) * 3 + (chosen[1],), n)
        print(f"   n={n}: flags {np.round(flags, 3)}")
    print("Pilot-rate sizing (PR B pilot, 400 draws/cell), R=4000:")
    print("  G1 at all-draw 0.918:", round(g1_pass(0.918, 4000), 3), " at 0.947:", round(g1_pass(0.947, 4000), 3))
    print("  firing floor (lower end >= 0.90) at firing coverage 0.99 over 920 / 2000 firing draws:",
          round(shown_lower_pass(0.99, 920, floor=0.90), 4), round(shown_lower_pass(0.99, 2000, floor=0.90), 4))


# ---------------------------------------------------------------------------------------------
# Rev 3.2 additions (PR C pilot, S-e).  Run: python -c "import sizing; sizing.rev32('<pilot>')"
# ---------------------------------------------------------------------------------------------


def rev32(pilot_path):
    """Plug-in pass probabilities of the rev 3.2 S-e gates from the PR C pilot, per configuration
    (estimated, known propensity), and the family product above each candidate training floor."""
    import re
    d = pd_read(pilot_path)
    z = stats.norm.ppf(1 - TAIL)
    for R in (4000, 8000):
        print(f"R={R}")
        for arm, tag in (("t_reference", "estimated"), ("known_propensity", "known")):
            cells = []
            for cell, g in d.groupby("cell", sort=False):
                v, j = map(int, re.search(r"v(\d+)_j(\d+)", cell).groups())
                shown = g[g[f"{arm}_withheld"].isna() & g.lost.isna()]
                cov = shown[f"{arm}_covered"].mean()
                alld = shown[f"{arm}_covered"].sum() / len(g)
                se2 = shown[f"{arm}_std_error"].to_numpy() ** 2
                psi = shown[f"{arm}_psi"].to_numpy()
                ratio = se2.mean() / psi.var(ddof=1)
                se_log = np.sqrt(se2.var(ddof=1) / se2.mean() ** 2 / R + (2 + stats.kurtosis(psi)) / (R - 1))
                vr = float(stats.norm.cdf((np.log(ratio) - np.log(0.93**2)) / se_log - z))
                band = band_pass(min(cov, 0.9999), int(R * len(shown) / len(g)), high=1.0)
                p = band * g1_pass(alld, R) * vr
                cells.append((j - j // v, cell, round(cov, 3), round(p, 3)))
            print(f"  {tag}:", [(c[1].replace('cluster_covariate', 'cov'), c[2], c[3]) for c in cells])
            for floor in (2, 4, 6, 8, 16):
                prod = np.prod([c[3] for c in cells if c[0] >= floor])
                print(f"    training floor {floor}: family product of cells at or above {prod:.3f}")


def pd_read(path):
    import pandas as pd
    return pd.read_csv(path)


# ---------------------------------------------------------------------------------------------
# Rev 3.3 additions (S-i clause (ii) redesign).  Run:
#   python -c "import sizing; sizing.rev33('<property-replicates.parquet>', '<pilot.csv.gz>')"
# ---------------------------------------------------------------------------------------------


def mcnemar_lower(b, c, conf=CONF):
    """Exact 99% lower end of the paired difference (b - c)/N on the discordant draws, as
    a Clopper-Pearson interval for b/(b+c) mapped to (2p - 1)(b + c)/N; N is passed by the caller."""
    if b + c == 0:
        return 0.0
    lo = stats.beta.ppf((1 - conf) / 2, b, c + 1) if b > 0 else 0.0
    return 2 * lo - 1  # times (b + c)/N by the caller


def clause_ii_power(b_rate, c_rate, n_firing, R_sims=4000, seed=7, pilot=None):
    """P(McNemar 99% lower end of oracle_node minus plug-in coverage on firing draws > 0).

    With ``pilot=(b, c, N)`` the rates are drawn from a Dirichlet posterior (predictive)."""
    rng = np.random.default_rng(seed)
    ok = 0
    for _ in range(R_sims):
        if pilot is None:
            pb, pc = b_rate, c_rate
        else:
            b0, c0, n0 = pilot
            pb, pc, _ = rng.dirichlet([b0 + 0.5, c0 + 0.5, n0 - b0 - c0 + 0.5])
        b, c, _ = rng.multinomial(n_firing, [pb, pc, 1 - pb - pc])
        ok += mcnemar_lower(b, c) * (b + c) / n_firing > 0
    return ok / R_sims


def rev33(run_path, pilot_path):
    import pandas as pd
    run = pd.read_parquet(run_path)
    pil = pd.read_csv(pilot_path, low_memory=False)
    print("Clause (ii'): oracle_node vs plug-in on firing draws (b = oracle covers, plug-in misses)")
    rows = {}
    for cell in sorted({c.rsplit("__", 2)[0] for c in run.cell.unique()}):
        for target in ("always", "never", "contrast"):
            o = run[run.cell == f"{cell}__{target}__oracle_node"].set_index("replicate")
            p = run[run.cell == f"{cell}__{target}__plugin"].set_index("replicate")
            if o.empty or p.empty:
                continue
            j = o.join(p, lsuffix="_o", rsuffix="_p", how="inner")
            f = j[j.firing_o == 1]
            if len(f) == 0:
                continue
            b = int(((f.covered_o == 1) & (f.covered_p == 0)).sum())
            c = int(((f.covered_o == 0) & (f.covered_p == 1)).sum())
            lo = mcnemar_lower(b, c) * (b + c) / len(f)
            rows[(cell, target)] = (b, c, len(f))
            print(f"  run {cell:16s} {target:8s} firing {len(f):5d} plug-in {f.covered_p.mean():.3f}"
                  f" oracle {f.covered_o.mean():.3f}  b={b} c={c}  99% lower end {lo:+.4f}")
    pc = pil[(pil.cell == "interior_n200") & (pil.target.astype(str).str.contains("always"))]
    pc = pc[pc.firing == 1]
    pb_ = int(((pc.oracle_node_covered == 1) & (pc.plugin_covered == 0)).sum())
    pcc = int(((pc.oracle_node_covered == 0) & (pc.plugin_covered == 1)).sum())
    print(f"  pilot interior_n200 always: firing {len(pc)} plug-in {pc.plugin_covered.mean():.3f}"
          f" oracle {pc.oracle_node_covered.mean():.3f} b={pb_} c={pcc}")
    b, c, n = rows[("interior_n200", "always")]
    for label, src in (("pilot", (pb_, pcc, len(pc))), ("run", (b, c, n))):
        nf = 1950  # expected firing draws at R = 4,000 (flag probability 0.50, minus losses)
        plug = clause_ii_power(src[0] / src[2], src[1] / src[2], nf, R_sims=2000)
        pred = clause_ii_power(0, 0, nf, R_sims=2000, pilot=src)
        print(f"  power at {nf} firing draws from the {label} rates: plug-in {plug:.4f}, predictive {pred:.4f}")


def rev33_margin(delta=0.05, n_firing=1950, seed=11):
    """Clause (ii') with a margin: the exact 99% lower end of b/N (c = 0 by construction: the
    oracle arm adds a non-negative variance at the same centre) at least ``delta``."""
    rng = np.random.default_rng(seed)
    print(f"Clause (ii') margin {delta}: P(CP 99% lower end of b/N >= {delta}) at {n_firing} firing draws")
    for label, (b0, n0) in {"pilot": (170, 1002), "run": (303, 1958), "law B run (held_n200)": (13, 2056),
                             "law A n400 run": (297, 1007), "clustered run": (308, 958)}.items():
        p = rng.beta(b0 + 0.5, n0 - b0 + 0.5, 2000)
        bs = rng.binomial(n_firing, p)
        lo = np.where(bs > 0, stats.beta.ppf(TAIL, bs, n_firing - bs + 1), 0.0)
        print(f"  {label:22s} rate {b0/n0:.3f}: predictive pass {np.mean(lo >= delta):.4f};"
              f" observed lower end {stats.beta.ppf(TAIL, b0, n0 - b0 + 1):.4f}")

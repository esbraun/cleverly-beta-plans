"""P1 plan rev 2 probes: design numbers for the remediated studies.

Run: /home/user/cleverly-tmle/.venv/bin/python -I probes.py <part>
Parts: crr_score, calib, hetero, slow, noweight; slow2 <c>; ctrl <c>
"""
import sys

import numpy as np
from scipy import stats
from scipy.special import expit, logit

rng = np.random.default_rng(20261105)
Z = stats.norm.ppf(0.975)


# ---------------------------------------------------------------- shipped rules, copied
def power_cell_pass_probability(power, replicates, confidence_level=0.99, floor=0.80):
    successes = np.arange(1, replicates + 1)
    tail = (1.0 - confidence_level) / 2.0
    lower = stats.beta.ppf(tail, successes, replicates - successes + 1)
    passing = successes[lower >= floor]
    return float(stats.binom.sf(int(passing.min()) - 1, replicates, power)) if passing.size else 0.0


def type_i_pass(size, R, ceiling=0.10, level=0.995):
    ks = np.arange(0, R + 1)
    up = stats.beta.ppf(level, ks + 1, np.maximum(R - ks, 1))
    kmax = ks[up <= ceiling].max()
    return float(stats.binom.cdf(kmax, R, size))


def calib_pass(R, ratio, bias_sd=0.0, sims=300, B=1000):
    """SE-ratio 99% bootstrap CI in [0.93,1.07] and coverage CP 99% CI in [0.92,0.98]."""
    ok = 0
    for _ in range(sims):
        est = rng.normal(bias_sd, 1, R)
        se = np.full(R, ratio)
        cov = np.abs(est) <= Z * se
        idx = rng.integers(0, R, (B, R))
        boot = se[idx].mean(1) / est[idx].std(1, ddof=1)
        lo, hi = np.quantile(boot, [0.005, 0.995])
        c = cov.sum()
        clo = stats.beta.ppf(0.005, c, R - c + 1)
        chi = stats.beta.ppf(0.995, c + 1, R - c)
        ok += (lo >= 0.93) and (hi <= 1.07) and (clo >= 0.92) and (chi <= 0.98)
    return ok / sims


# ---------------------------------------------------------------- the observational law
def obs_law(N, seed=1):
    r = np.random.default_rng(seed)
    W = r.uniform(-1, 1, (N, 3))
    lp = 0.4 * W[:, 0] - 0.5 * W[:, 1] + 0.3 * W[:, 2]
    lm = lambda a: -0.3 + 0.6 * W[:, 0] - 0.4 * W[:, 1] + a * (
        0.3 + 0.5 * W[:, 0] + 0.4 * np.sin(np.pi * W[:, 2])
    )
    return W, lp, lm, r


def projection_parts(W, pi1, mu, A, Y, F):
    N = len(A)
    tau = mu(1) - mu(0)
    M = F.T @ F / N
    beta0 = np.linalg.solve(M, F.T @ tau / N)
    pa = np.where(A == 1, pi1, 1 - pi1)
    ic = np.linalg.solve(
        M, (F * (tau - F @ beta0)[:, None] + F * ((2 * A - 1) / pa * (Y - mu(A)))[:, None]).T
    ).T
    return M, beta0, ic


def debiased(F, M, A, Y, mun, pin1, weight=True):
    """Population (large-N) linear Method-2 debiasing; returns the projection."""
    N = len(A)
    mA = np.where(A == 1, mun(1), mun(0))
    X = F * (2 * A - 1)[:, None]
    pa = np.where(A == 1, pin1, 1 - pin1)
    w = 1 / pa if weight else np.ones(N)
    g = np.linalg.solve((X * w[:, None]).T @ X / N, (X * w[:, None]).T @ (Y - mA) / N)
    t = mun(1) - mun(0) + 2 * (F @ g)
    return np.linalg.solve(M, F.T @ t / N)


def part_crr_score():
    """Gateaux check of the log-CRR assess_score risk-difference IC (finding 1)."""
    Vs = np.array([0, 0, 1, 1, 2, 2], float)
    pW = np.array([0.2, 0.1, 0.15, 0.2, 0.15, 0.2])
    pi1 = np.array([0.3, 0.5, 0.6, 0.4, 0.7, 0.45])
    mu = {1: np.array([0.5, 0.7, 0.6, 0.8, 0.75, 0.9]), 0: np.array([0.4, 0.3, 0.5, 0.35, 0.3, 0.45])}
    cells = [(w, a, y) for w in range(6) for a in (0, 1) for y in (0, 1)]

    def joint(pW, pi1, mu):
        return np.array([pW[w] * (pi1[w] if a else 1 - pi1[w]) * (mu[a][w] if y else 1 - mu[a][w])
                         for w, a, y in cells])

    def law(j):
        pW = np.array([sum(j[i] for i, c in enumerate(cells) if c[0] == w) for w in range(6)])
        p1 = np.array([sum(j[i] for i, c in enumerate(cells) if c[0] == w and c[1] == 1) for w in range(6)]) / pW
        m = {}
        for a in (0, 1):
            num = np.array([sum(j[i] for i, c in enumerate(cells) if c[:2] == (w, a) and c[2] == 1) for w in range(6)])
            den = np.array([sum(j[i] for i, c in enumerate(cells) if c[:2] == (w, a)) for w in range(6)])
            m[a] = num / den
        return pW, p1, m

    P0 = joint(pW, pi1, mu)
    s = 0.2 + 0.3 * Vs - 0.1 * (Vs == 1)  # fixed external log-CRR score

    def risk(pW, m, th):
        return pW @ ((m[1] + m[0]) * np.log1p(np.exp(th)) - m[1] * th)

    def fn(j):
        pW, _, m = law(j)
        c = np.log((pW @ m[1]) / (pW @ m[0]))
        return risk(pW, m, s) - risk(pW, m, np.full(6, c))

    pW_, p_, m_ = law(P0)
    c0 = np.log((pW_ @ m_[1]) / (pW_ @ m_[0]))

    def ic_fixed(th, w, a, y, R):
        L = (m_[1][w] + m_[0][w]) * np.log1p(np.exp(th[w])) - m_[1][w] * th[w]
        pa = p_[w] if a else 1 - p_[w]
        d = (np.log1p(np.exp(th[w])) - th[w]) if a else np.log1p(np.exp(th[w]))
        return L + d / pa * (y - m_[a][w]) - R

    Rs, Rc = risk(pW_, m_, s), risk(pW_, m_, np.full(6, c0))
    cvec = np.full(6, c0)
    ic = np.array([ic_fixed(s, *cell, Rs) - ic_fixed(cvec, *cell, Rc) for cell in cells])
    for eps in (1e-5, 1e-6, 1e-7):
        worst = 0.0
        for k in range(len(cells)):
            pt = np.zeros(len(cells)); pt[k] = 1
            num = (fn((1 - eps) * P0 + eps * pt) - fn(P0)) / eps
            worst = max(worst, abs(num - ic[k]))
        print(f"log-CRR assess_score risk diff IC (fixed-c form) Gateaux max error at eps={eps:g}: {worst:.2e}")


def part_calib():
    for ratio, bias in ((1.0, 0.0), (0.99, 0.0), (0.98, 0.0), (0.965, 0.0), (1.0, 0.07), (1.0, 0.1)):
        print(f"calibration pass prob R=2400 SE ratio={ratio} bias/SD={bias}: {calib_pass(2400, ratio, bias):.3f}")
    print(f"type-I pass prob (shipped rule, ceiling 0.10, CP 0.995) R=2400 size=0.05: {type_i_pass(0.05, 2400):.3f}")


def part_hetero():
    """Heterogeneity test on the trial power law, model Linear(W1, W3), df = 2 (finding 4)."""
    N = 2_000_000
    r = np.random.default_rng(3)
    W = r.uniform(-1, 1, (N, 3))
    A = r.binomial(1, 0.5, N)
    for slope in (0.0, 0.10):
        mu = lambda a: 0.4 + 0.1 * W[:, 1] + a * (0.2 + slope * W[:, 0])
        Y = r.binomial(1, mu(A))
        F = np.column_stack([np.ones(N), W[:, 0], W[:, 2]])
        M, beta0, ic = projection_parts(W, np.full(N, 0.5), mu, A, Y, F)
        S = np.cov(ic[:, 1:].T)
        for n in (2000, 4000):
            lam = n * beta0[1:] @ np.linalg.solve(S, beta0[1:])
            crit = stats.chi2.ppf(0.95, 2)
            pw = stats.ncx2.sf(crit, 2, lam) if lam > 0 else 0.05
            line = f"slope={slope} n={n}: beta0={np.round(beta0, 4)} slope SDs={np.round(np.sqrt(np.diag(S)), 3)} lambda={lam:.2f} power(df=2)={pw:.3f}"
            if slope > 0:
                line += f" P(pass shipped power rule, R=1000)={power_cell_pass_probability(pw, 1000):.3f}"
            print(line)


def rate_pass(bias, sd, R, upper, sims=300, B=500, want_below=True):
    """P(99% percentile-bootstrap upper end of the log|bias| slope < upper) (shipped rate, bias)."""
    sizes = np.array([1000.0, 4000.0, 16000.0])
    x = np.log(sizes); xc = x - x.mean(); den = (xc ** 2).sum()
    ok = 0
    for _ in range(sims):
        draws = np.empty((B, 3)); obs = np.empty(3)
        for j in range(3):
            e = rng.normal(bias[j], sd[j], R)
            obs[j] = np.log(abs(e.mean()) + 1e-300)
            idx = rng.integers(0, R, (B, R))
            draws[:, j] = np.log(np.abs(e[idx].mean(1)) + 1e-300)
        slopes = (draws * xc).sum(1) / den
        hi = np.quantile(slopes, 0.995)
        ok += (hi < upper) if want_below else (hi >= upper)
    return ok / sims


def part_slow():
    """slow_both ladder: predicted remainder by large-N quadrature (finding 2)."""
    W, lp, lm, r = obs_law(2_000_000, seed=5)
    pi1 = expit(lp)
    mu = lambda a: expit(lm(a))
    A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
    F = np.column_stack([np.ones(len(A)), W[:, 0], W[:, 2]])
    M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
    sd = ic.std(0)
    h = W[:, 1] * W[:, 2] + 0.5 * W[:, 0] * W[:, 1]  # breaks the level sets of pi0 and mu0
    c = 3.0
    rows = {}
    for n in (1000, 4000, 16000):
        off = c * n ** (-1 / 3)
        pin1 = expit(lp + off * h)
        mun = lambda a: expit(lm(a) + off * h)
        se = sd / np.sqrt(n)
        b_ep = debiased(F, M, A, Y, mun, pin1)
        b_t = np.linalg.solve(M, F.T @ (mun(1) - mun(0)) / len(A))
        b_uw = debiased(F, M, A, Y, mun, pin1, weight=False)
        rows[n] = ((b_ep - beta0) / se, (b_t - beta0) / se, (b_uw - beta0) / se, b_ep - beta0, b_t - beta0, se)
        print(f"n={n} offset={off:.3f}: EP bias/SE={np.round(rows[n][0], 3)}  T-learner bias/SE={np.round(rows[n][1], 3)}  unit-weight bias/SE={np.round(rows[n][2], 3)}")
    term = 1  # the W1 slope
    for name, k in (("EP", 3), ("T-learner", 4)):
        bias = [rows[n][k][term] for n in (1000, 4000, 16000)]
        sds = [rows[n][5][term] for n in (1000, 4000, 16000)]
        x = np.log([1000, 4000, 16000]); y = np.log(np.abs(bias))
        print(f"{name} W1-slope predicted log|bias| slope: {np.polyfit(x, y, 1)[0]:.3f}")
        if name == "EP":
            print(f"  P(rate gate passes: 99% upper end of slope < -0.45), R=2400: {rate_pass(bias, sds, 2400, -0.45):.3f}")
        else:
            print(f"  P(control fails the gate: 99% upper end >= -0.45), R=500: {rate_pass(bias, sds, 500, -0.45, want_below=False):.3f}")


def part_noweight():
    """no_weight control law: wide overlap, mu error correlated with pi (finding 3)."""
    N = 2_000_000
    r = np.random.default_rng(9)
    W = r.uniform(-1, 1, (N, 3))
    lp = 2.5 * W[:, 0]
    pi1 = expit(lp)
    lm = lambda a: -0.3 + 0.6 * W[:, 0] - 0.4 * W[:, 1] + a * (0.3 + 0.5 * W[:, 0] + 0.4 * np.sin(np.pi * W[:, 2]))
    mu = lambda a: expit(lm(a))
    A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
    F = np.column_stack([np.ones(N), W[:, 0], W[:, 2]])
    M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
    print("pi range:", np.round([pi1.min(), pi1.max()], 3))
    # declared wrong outcome fit: the true logit with an error 1.2 * W1^2 * (2a - 1) ... in arm 1 only
    err = lambda a: a * 1.5 * (W[:, 0] ** 2 - 1 / 3) + (1 - a) * (-1.0) * W[:, 0]
    mun = lambda a: expit(lm(a) + err(a))
    for n in (4000,):
        se = ic.std(0) / np.sqrt(n)
        bw = debiased(F, M, A, Y, mun, pi1)
        bu = debiased(F, M, A, Y, mun, pi1, weight=False)
        bt = np.linalg.solve(M, F.T @ (mun(1) - mun(0)) / N)
        print(f"n={n} 1/pi-weighted bias/SE={np.round((bw - beta0) / se, 2)} unit-weight bias/SE={np.round((bu - beta0) / se, 2)} T-learner bias/SE={np.round((bt - beta0) / se, 2)}")
        b = np.abs((bu - beta0) / se).max()
        print(f"  unit-weight worst |bias|/SE={b:.2f}: coverage of that term={stats.norm.cdf(Z - b) - stats.norm.cdf(-Z - b):.3f}")


if __name__ == "__main__" and sys.argv[1] not in ("slow2", "ctrl"):
    {"crr_score": part_crr_score, "calib": part_calib, "hetero": part_hetero,
     "slow": part_slow, "noweight": part_noweight}[sys.argv[1]]()


def exact_debiased(F, pi0, mu0, pin, mun, weight=True):
    """Population debiased projection with the arm sum done exactly (no outcome noise)."""
    N = F.shape[0]
    wsum = np.zeros(N); rhs = np.zeros(N)
    for a, p0, pn in ((1, pi0, pin), (0, 1 - pi0, 1 - pin)):
        w = p0 / pn if weight else p0
        wsum += w
        rhs += (2 * a - 1) * w * (mu0(a) - mun(a))
    G = (F * wsum[:, None]).T @ F / N
    g = np.linalg.solve(G, F.T @ rhs / N)
    M = F.T @ F / N
    return np.linalg.solve(M, F.T @ (mun(1) - mun(0) + 2 * (F @ g)) / N)


def part_slow2():
    W, lp, lm, r = obs_law(2_000_000, seed=5)
    pi1 = expit(lp); mu = lambda a: expit(lm(a))
    A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
    F = np.column_stack([np.ones(len(A)), W[:, 0], W[:, 2]])
    M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
    sd = ic.std(0)
    h = W[:, 0] ** 2 - 1 / 3 + W[:, 0] * W[:, 2]  # not a function of the pi0 or mu0 index
    c = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
    out = {"EP": [], "T": [], "UW": []}; sds = []
    for n in (1000, 4000, 16000):
        off = c * n ** (-1 / 3)
        pin = expit(lp + off * h)
        mun = lambda a: expit(lm(a) + off * a * (h + W[:, 0]))  # arm-1 error loading on the W1 term
        se = sd / np.sqrt(n); sds.append(sd[1] / np.sqrt(n))
        bep = exact_debiased(F, pi1, mu, pin, mun) - beta0
        bt = np.linalg.solve(M, F.T @ (mun(1) - mun(0)) / len(A)) - beta0
        buw = exact_debiased(F, pi1, mu, pin, mun, weight=False) - beta0
        out["EP"].append(bep[1]); out["T"].append(bt[1]); out["UW"].append(buw[1])
        print(f"c={c} n={n} offset={off:.3f}: EP bias/SE={np.round(bep / se, 4)} T-learner bias/SE={np.round(bt / se, 3)} unit-weight bias/SE={np.round(buw / se, 3)}")
    x = np.log([1000, 4000, 16000])
    for k in out:
        print(f"{k} W1-slope predicted log|bias| slope: {np.polyfit(x, np.log(np.abs(out[k])), 1)[0]:.3f}")
    print(f"P(EP passes rate gate, 99% upper end of bias slope < -0.45, R=2400 per rung): {rate_pass(out['EP'], sds, 2400, -0.45):.3f}")
    print(f"P(T-learner control fails the gate, R=2400 per rung): {rate_pass(out['T'], sds, 2400, -0.45, want_below=False):.3f}")
    for n, b in zip((1000, 4000, 16000), out["EP"]):
        bs = b / (sd[1] / np.sqrt(n))
        print(f"EP n={n} bias/SD={bs:.4f} coverage={stats.norm.cdf(Z - bs) - stats.norm.cdf(-Z - bs):.4f}")


if __name__ == "__main__" and sys.argv[1] == "slow2":
    part_slow2()


def part_ctrl():
    """Control power on slow_both: the T-learner's first-order bias, per rung (R=500)."""
    import io, contextlib
    W, lp, lm, r = obs_law(2_000_000, seed=5)
    pi1 = expit(lp); mu = lambda a: expit(lm(a))
    A = r.binomial(1, pi1); Y = r.binomial(1, mu(A))
    F = np.column_stack([np.ones(len(A)), W[:, 0], W[:, 2]])
    M, beta0, ic = projection_parts(W, pi1, mu, A, Y, F)
    sd = ic.std(0)
    h = W[:, 0] ** 2 - 1 / 3 + W[:, 0] * W[:, 2]
    c = float(sys.argv[2])
    for n in (1000, 4000, 16000):
        off = c * n ** (-1 / 3)
        pin = expit(lp + off * h)
        mun = lambda a: expit(lm(a) + off * a * (h + W[:, 0]))
        bt = (np.linalg.solve(M, F.T @ (mun(1) - mun(0)) / len(A)) - beta0)[1] / (sd[1] / np.sqrt(n))
        bep = (exact_debiased(F, pi1, mu, pin, mun) - beta0)[1] / (sd[1] / np.sqrt(n))
        # shipped standardized-bias screen: 99% interval of bias/SD inside +-0.25 (MC SE 1/sqrt(R))
        R = 2400
        hw = stats.norm.ppf(0.995) / np.sqrt(R)
        p_ep = stats.norm.cdf((0.25 - hw - bep) * np.sqrt(R)) - stats.norm.cdf((-0.25 + hw - bep) * np.sqrt(R))
        Rc = 500; hwc = stats.norm.ppf(0.995) / np.sqrt(Rc)
        p_ctrl_fail = 1 - (stats.norm.cdf((0.25 - hwc - bt) * np.sqrt(Rc)) - stats.norm.cdf((-0.25 + hwc - bt) * np.sqrt(Rc)))
        cov_t = stats.norm.cdf(Z - bt) - stats.norm.cdf(-Z - bt)
        print(f"c={c} n={n}: EP W1 bias/SD={bep:.4f} P(EP inside +-0.25, R=2400)={p_ep:.3f} | T-learner W1 bias/SD={bt:.3f} coverage={cov_t:.3f} P(control outside +-0.25, R=500)={p_ctrl_fail:.3f}")


if __name__ == "__main__" and sys.argv[1] == "ctrl":
    part_ctrl()

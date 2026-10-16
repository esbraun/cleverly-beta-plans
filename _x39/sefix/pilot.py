"""SE-fix pilot: interval methods on the S2 band law and on one S2 truth row.

Usage: python pilot.py MODE START STOP OUT [B]
  MODE band   : S2 band law (0.25, 0, 3.5), n 64,000, K 5, m 3, plans low high respond switch mix
                mixlast; 11 estimands (6 means, 5 contrasts vs low); pilot-stream seeds (the seeds of
                ``_x39/banddiag/fit_S2_64000_*.jsonl``, the band pilot's own replicates).
  MODE switch : S2 truth row ``categorical_k5_switch`` (0.5, 0.1, 3.5), n 72,000, plans low switch;
                3 estimands; seeds D.stream_seed("sefix|S2:categorical_k5_switch|n72000", r).

Per replicate it fits the rev-4 numpy LTMLE (eng.Plan; equal to cleverly to 1e-12 in the estimate and
to the ddof factor in the SE, check.py) on the sample collapsed to distinct rows, then:
  IC Wald; stacked-equation sandwich Wald (static and rule plans only); delete-a-group jackknife
  (G = 50, t_49 reference); nonparametric bootstrap with full GLM refits (multinomial counts, B draws):
  bootstrap-SE Wald, percentile, basic, bootstrap-t (equal-tailed and symmetric), BCa (acceleration from
  the IC); joint bands: package Rademacher (2,000 draws, random_state 0, the package function), exact
  Gaussian N(0, R) critical value (100,000 draws, order statistic ceil(0.95 (B+1))), bootstrap sup-t
  studentized, bootstrap sup-t with bootstrap SEs.
Writes one JSON line per replicate with every interval, the IC diagnostics and timings.
"""
from __future__ import annotations

import json
import math
import sys
import time
import warnings

import numpy as np
from scipy.stats import norm, t as student

sys.path[:0] = ["/home/claude/x39-head-wt/src", "/home/claude/x39-head-wt"]
sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x39/sefix")
import eng  # noqa: E402
from cleverly.inference.multiplier import multiplier_critical_value  # noqa: E402
from tests import discrete_law_longitudinal_horizon as law_  # noqa: E402
from tests import long_horizon_design as D  # noqa: E402
from tests.discrete_law_longitudinal_horizon import Law  # noqa: E402

ALPHA = 0.05
Z = float(norm.ppf(1 - ALPHA / 2))
G = 50
SANDWICH_PLANS = {"low", "high", "respond", "switch"}


def setup(mode):
    if mode == "band":
        config, plans, n = D.band_config("S2")
        recs = []
        import glob
        for f in sorted(glob.glob("/home/claude/cleverly-beta-plans/_x39/banddiag/fit_S2_64000_*.jsonl")):
            recs += [json.loads(x) for x in open(f)]
        seeds = {r["replicate"]: r["seed"] for r in recs}
        return config.law, n, plans, (lambda r: seeds[r])
    if mode == "switch":
        law = Law(0.5, 0.1, 3.5)
        return law, 72_000, ("low", "switch"), (lambda r: D.stream_seed("sefix|S2:categorical_k5_switch|n72000", r))
    raise ValueError(mode)


def collapse(df):
    key = df.fillna(-9.0).to_numpy()
    uniq, first, inverse, counts = np.unique(key, axis=0, return_index=True, return_inverse=True,
                                             return_counts=True)
    sub = df.iloc[first].reset_index(drop=True).copy()
    return sub, inverse.reshape(-1), counts.astype(float)


def names_for(plans):
    ref = plans[0]
    out = [(f"ey_regimen[{p}]", p, None) for p in plans]
    out += [(f"ate_regimen[{p} vs {ref}]", p, ref) for p in plans[1:]]
    return out


def fit_all(Ps, p, names):
    vals, curves = {}, {}
    for pl, P in Ps.items():
        vals[pl], curves[pl] = P.run(p)
    psi = np.array([vals[a] - (vals[b] if b else 0.0) for _, a, b in names])
    Dm = np.column_stack([curves[a] - (curves[b] if b else 0.0) for _, a, b in names])
    return psi, Dm


def wsd(p, Dm, n):
    mu = p @ Dm
    return np.sqrt(np.maximum(p @ (Dm - mu) ** 2, 0.0) / n)


def order_stat(x, q):
    """The ceil(q (B+1))-th smallest of B draws (1-based), clipped to [1, B]."""
    xs = np.sort(x)
    k = int(math.ceil(q * (len(xs) + 1)))
    return xs[min(max(k, 1), len(xs)) - 1]


def lower_stat(x, q):
    """The floor(q (B+1))-th smallest (the matching lower order statistic)."""
    xs = np.sort(x)
    k = int(math.floor(q * (len(xs) + 1)))
    return xs[min(max(k, 1), len(xs)) - 1]


def gauss_crit(Dm, rng, draws=100_000):
    C = np.cov(Dm, rowvar=False)
    sd = np.sqrt(np.diag(C))
    R = C / np.outer(sd, sd)
    w, V = np.linalg.eigh(R)
    F = V * np.sqrt(np.clip(w, 0, None))
    Zs = rng.standard_normal((draws, R.shape[0])) @ F.T
    return float(order_stat(np.abs(Zs).max(1), 1 - ALPHA))


def run(mode, start, stop, out, B):
    law, n, plans, seed_of = setup(mode)
    K, m = 5, 3
    names = names_for(plans)
    truths = np.array([law_.truth(K, m, a, law) - (law_.truth(K, m, b, law) if b else 0.0) for _, a, b in names])
    tq = float(student.ppf(1 - ALPHA / 2, G - 1))
    with open(out, "a") as fh:
        for r in range(start, stop):
            t0 = time.process_time()
            seed = int(seed_of(r))
            df = law_.draw(K, m, n, seed, law)
            sub, inverse, counts = collapse(df)
            fr = eng.sample_frame(sub, K, m)
            p0 = counts / n
            fr.p = p0
            Ps = {pl: eng.Plan(fr, pl) for pl in plans}
            for pl in plans:
                Ps[pl].run(p0, warm=False, keep=True)
            psi, Dm = fit_all(Ps, p0, names)
            se = wsd(p0, Dm, n) * math.sqrt(n / (n - 1))  # cleverly's ddof = 1
            t_fit = time.process_time() - t0
            # IC diagnostics (uncentred moments of the curve; the curve has mean ~0)
            m2 = p0 @ Dm ** 2
            m3 = p0 @ Dm ** 3
            m4 = p0 @ Dm ** 4
            gamma = m3 / m2 ** 1.5
            kappa = m4 / m2 ** 2
            kish = n / kappa
            q2 = 0.275 * (kappa - 3) - 4.23 * gamma ** 2 - 6.70
            edgeworth = 0.0584 * q2 / n
            accel = (counts @ Dm ** 3) / (6 * (counts @ Dm ** 2) ** 1.5)
            # stacked-equation sandwich (static and rule plans; contrasts by IF difference)
            t1 = time.process_time()
            se_sw = np.full(len(names), np.nan)
            IFs = {}
            for pl in plans:
                if pl not in SANDWICH_PLANS:
                    continue
                est = eng.E.Estimator(fr, pl, "glm", targeted=True)
                est.fr = fr
                est.fit()
                IFs[pl] = est.influence()
            for j, (_, a, b) in enumerate(names):
                if a in IFs and (b is None or b in IFs):
                    f = IFs[a] - (IFs[b] if b else 0.0)
                    se_sw[j] = math.sqrt(max(p0 @ (f - p0 @ f) ** 2, 0.0) / n)
            t_sw = time.process_time() - t1
            # grouped jackknife
            t1 = time.process_time()
            grng = np.random.default_rng([seed, 7])
            group = grng.permutation(n) % G
            jk = np.empty((G, len(names)))
            for g in range(G):
                cg = counts - np.bincount(inverse[group == g], minlength=len(counts))
                jk[g], _ = fit_all(Ps, cg / cg.sum(), names)
            se_jk = np.sqrt((G - 1) / G * np.sum((jk - jk.mean(0)) ** 2, axis=0))
            t_jk = time.process_time() - t1
            # bootstrap
            t1 = time.process_time()
            brng = np.random.default_rng([seed, 11])
            bpsi = np.empty((B, len(names)))
            bse = np.empty((B, len(names)))
            for b in range(B):
                cb = brng.multinomial(n, p0).astype(float)
                pb = cb / n
                bpsi[b], Db = fit_all(Ps, pb, names)
                bse[b] = wsd(pb, Db, n) * math.sqrt(n / (n - 1))
            t_boot = time.process_time() - t1
            # joint critical values
            t1 = time.process_time()
            full = np.repeat(Dm, counts.astype(int), axis=0)
            crit_rad = multiplier_critical_value(full, se, n=n, n_replicates=2000, kind="rademacher",
                                                 random_state=0)
            t_rad = time.process_time() - t1
            t1 = time.process_time()
            crit_gau = gauss_crit(full, np.random.default_rng([seed, 13]))
            t_gau = time.process_time() - t1
            tstar = (bpsi - psi) / bse
            crit_supt = float(order_stat(np.abs(tstar).max(1), 1 - ALPHA))
            sdb = bpsi.std(0, ddof=1)
            crit_supt_b = float(order_stat((np.abs(bpsi - psi) / sdb).max(1), 1 - ALPHA))
            iv = {}
            iv["wald"] = np.column_stack([psi - Z * se, psi + Z * se])
            iv["sandwich"] = np.column_stack([psi - Z * se_sw, psi + Z * se_sw])
            iv["jackknife_t"] = np.column_stack([psi - tq * se_jk, psi + tq * se_jk])
            iv["boot_se"] = np.column_stack([psi - Z * sdb, psi + Z * sdb])
            lo = np.array([lower_stat(bpsi[:, j], ALPHA / 2) for j in range(len(names))])
            hi = np.array([order_stat(bpsi[:, j], 1 - ALPHA / 2) for j in range(len(names))])
            iv["percentile"] = np.column_stack([lo, hi])
            iv["basic"] = np.column_stack([2 * psi - hi, 2 * psi - lo])
            tlo = np.array([lower_stat(tstar[:, j], ALPHA / 2) for j in range(len(names))])
            thi = np.array([order_stat(tstar[:, j], 1 - ALPHA / 2) for j in range(len(names))])
            iv["boot_t"] = np.column_stack([psi - thi * se, psi - tlo * se])
            tsym = np.array([order_stat(np.abs(tstar[:, j]), 1 - ALPHA) for j in range(len(names))])
            iv["boot_t_sym"] = np.column_stack([psi - tsym * se, psi + tsym * se])
            z0 = norm.ppf(np.clip((bpsi < psi).mean(0) + 0.5 * (bpsi == psi).mean(0), 1 / (B + 1), B / (B + 1)))
            bca = []
            for j in range(len(names)):
                a = accel[j]
                levels = []
                for zq in (norm.ppf(ALPHA / 2), norm.ppf(1 - ALPHA / 2)):
                    levels.append(norm.cdf(z0[j] + (z0[j] + zq) / (1 - a * (z0[j] + zq))))
                bca.append((lower_stat(bpsi[:, j], levels[0]), order_stat(bpsi[:, j], levels[1])))
            iv["bca"] = np.array(bca)
            iv["band_rademacher"] = np.column_stack([psi - crit_rad * se, psi + crit_rad * se])
            iv["band_gauss"] = np.column_stack([psi - crit_gau * se, psi + crit_gau * se])
            iv["band_supt"] = np.column_stack([psi - crit_supt * se, psi + crit_supt * se])
            iv["band_supt_bootse"] = np.column_stack([psi - crit_supt_b * sdb, psi + crit_supt_b * sdb])
            iv["band_gauss_jk"] = np.column_stack([psi - crit_gau * se_jk, psi + crit_gau * se_jk])
            rec = dict(mode=mode, replicate=r, seed=seed, n=n, B=B, names=[x[0] for x in names],
                       truth=truths.tolist(), psi=psi.tolist(), se=se.tolist(), se_sw=se_sw.tolist(),
                       se_jk=se_jk.tolist(), sd_boot=sdb.tolist(), gamma=gamma.tolist(), kappa=kappa.tolist(),
                       kish=kish.tolist(), edgeworth=edgeworth.tolist(), accel=accel.tolist(), z0=z0.tolist(),
                       crit=dict(rademacher=crit_rad, gauss=crit_gau, supt=crit_supt, supt_bootse=crit_supt_b),
                       intervals={k: v.tolist() for k, v in iv.items()}, distinct_rows=int(len(counts)),
                       cpu=dict(fit=t_fit, sandwich=t_sw, jackknife=t_jk, bootstrap=t_boot, rademacher=t_rad,
                                gauss=t_gau, total=time.process_time() - t0))
            np.savez_compressed(out.replace(".jsonl", f"_draws_{r}.npz"), psi=bpsi.astype(np.float32),
                                se=bse.astype(np.float32), jk=jk.astype(np.float32))
            fh.write(json.dumps(rec) + "\n")
            fh.flush()


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    mode, start, stop, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    B = int(sys.argv[5]) if len(sys.argv) > 5 else 199
    run(mode, start, stop, out, B)

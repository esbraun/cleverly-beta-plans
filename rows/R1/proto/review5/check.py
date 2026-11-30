"""Plan review 5 checks of the rev-7 control-variate calibration leg (R1 plan 5.1).

Run from the r1-studies worktree (8f2ac426) with PYTHONPATH=<worktree>/src:<worktree>:

    check.py var       # var_eff against the pooled-row variance of the coded oracle curve
    check.py witness   # witness 1 on each pilot row: true oracle and the two mutated oracles
    check.py paired    # paired-gate probability of riesz-point against R
    check.py wo DIAG   # weak-overlap: pilot block vs fresh draws, oracle-term coverage
    check.py power     # SE-leg pass probability against the true ratio at the declared R

Algebraic note: Var-hat(e - L) + 2 Cov-hat(e - L, L) = Var-hat(e) - Var-hat(L) on any sample, so
SD_cv^2 = Var-hat(e) + (var_eff / n - Var-hat(L)). It is unbiased for Var(e) iff
n Var(L_coded) = var_eff, whatever L's relation to e.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

from tests.studies import _riesz_laws as L
from tests.studies.evidence.seeds import stream_seed

sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/R1/proto/rev7")
import cvratio as C  # noqa: E402


def phi_rows(law, frame, truths, mutate=None):
    w1, w2, w3 = (frame[c].to_numpy() for c in ("W1", "W2", "W3"))
    a = frame["A"].to_numpy()
    y = np.nan_to_num(frame["Y"].to_numpy())
    seen = frame["R"].to_numpy() if "R" in frame else np.ones(len(a))
    g = law.g(w1, w2, w3)
    q1, q0 = law.q(1.0, w1, w2, w3), law.q(0.0, w1, w2, w3)
    p1, p0 = law.pi(1.0, w1, w2, w3), law.pi(0.0, w1, w2, w3)
    r1 = a * seen / (g * p1) * (y - q1)
    r0 = (1 - a) * seen / ((1 - g) * p0) * (y - q0)
    if mutate == "drop_residual":
        r1, r0 = 0 * r1, 0 * r0
    phi1 = r1 + q1 - truths["ey1"]
    phi0 = r0 + q0 - truths["ey0"]
    sign = 1.0 if mutate == "flip_control" else -1.0
    return {"ate": phi1 + sign * phi0,
            "rr": phi1 / truths["ey1"] + sign * phi0 / truths["ey0"]}


def dose_rows(frame, psi, mutate=None):
    a, w1, w3, y = (frame[c].to_numpy() for c in ("A", "W1", "W3", "Y"))
    res = L.ratio("smooth", a, w1, w3) * (y - L.dose_mean(a, w1, w3))
    if mutate == "drop_residual":
        res = 0 * res
    shift = L.dose_mean(L.smooth_map(a), w1, w3) - psi
    if mutate == "flip_control":  # no control arm: flip the shift term instead
        shift = -shift
    return res + shift


def var_check():
    big = 4_000_000
    for name, law in (("NA", L.NA), ("DL-point", L.DL_POINT), ("DL-mar", L.DL_MAR),
                      ("WO moderate", L.overlap_law("moderate"))):
        t = L.arm_truths(law)
        fr = law.draw(big, 987654321)
        rows = phi_rows(law, fr, t)
        for est in ("ate", "rr"):
            p = rows[est]
            v = p.var()
            se_v = np.sqrt(((p - p.mean()) ** 2).var() / big)
            print(f"{name:12s} {est}: mean(phi) {p.mean():+.5f} (se {p.std()/np.sqrt(big):.5f}) "
                  f"Var(phi)/var_eff {v / t['var_' + est]:.4f} (se {se_v / t['var_' + est]:.4f})")
    dt = L.dose_truths()
    fr = L.draw_dose(big, 987654321)
    p = dose_rows(fr, dt["smooth"])
    se_v = np.sqrt(((p - p.mean()) ** 2).var() / big)
    print(f"DL-mtp smooth: mean(phi) {p.mean():+.5f} Var(phi)/var_eff {p.var()/dt['var_smooth']:.4f}"
          f" (se {se_v/dt['var_smooth']:.4f})")


def agreement(est, se, lin, var_eff, n, rng, boot=1000):
    est, se, lin = map(np.asarray, (est, se, lin))

    def one(i):
        e, l = est[i], lin[i]
        r = e - l
        emp = se[i].mean() / e.std(ddof=1)
        cv = se[i].mean() / np.sqrt(var_eff / n + r.var(ddof=1) + 2 * np.cov(r, l)[0, 1])
        return emp, cv
    full = np.array(one(np.arange(len(est))))
    b = np.array([one(rng.integers(0, len(est), len(est))) for _ in range(boot)])
    d = b[:, 0] - b[:, 1]
    return full, (full[0] - full[1]) / d.std(ddof=1), b[:, 1].std(ddof=1)


def witness():
    from tests.studies import riesz_point as sp, riesz_point_pilot as pp
    from tests.studies import riesz_direct as sd, riesz_direct_pilot as dp
    rng = np.random.default_rng(1)
    t = pd.read_csv(pp.DRAWS_CSV)
    t = t[(t.n == 2000) & t.arm.isin(["A-both", "D-both"]) & t.estimand.isin(["ate", "rr"])]
    truths = L.arm_truths(sp.LAW)
    frames = {r: sp.LAW.draw(2000, stream_seed(sp.STUDY, pp.STREAM, 2000, int(r)))
              for r in sorted(t.replicate.unique())}
    for mut in (None, "drop_residual", "flip_control"):
        lin = {r: {k: v.mean() for k, v in phi_rows(sp.LAW, f, truths, mut).items()}
               for r, f in frames.items()}
        for (arm, est), g in t.groupby(["arm", "estimand"]):
            g = g.sort_values("replicate")
            l = np.array([lin[r][est] for r in g.replicate]) + g.truth.to_numpy()
            full, z, cvsd = agreement(g.estimate, g.std_error, l, truths["var_" + est], 2000, rng)
            print(f"point {arm} {est} oracle={mut}: emp {full[0]:.4f} cv {full[1]:.4f} "
                  f"(cv boot SD {cvsd:.4f}) z(emp-cv) {z:+.2f} -> {'FAIL' if abs(z) > 3.5 else 'pass'}")
    d = pd.read_csv(dp.DRAWS_CSV)
    d = d[d.pilot == "calibration"]
    for law in ("dl_point", "dl_mar", "dl_na", "dl_mtp"):
        g = d[d.law == law].sort_values("replicate")
        fr = [sd.draw(law, 4000, stream_seed(sd.STUDY, dp.STREAMS["calibration"], law, 4000, int(r)))
              for r in g.replicate]
        for mut in (None, "drop_residual", "flip_control"):
            if law == "dl_mtp":
                dt = L.dose_truths()
                l = [dt["smooth"] + dose_rows(f, dt["smooth"], mut).mean() for f in fr]
                ve = dt["var_smooth"]
            else:
                lw = sd.ARM_LAWS[law]
                tr = L.arm_truths(lw)
                l = [tr["ate"] + phi_rows(lw, f, tr, mut)["ate"].mean() for f in fr]
                ve = tr["var_ate"]
            full, z, cvsd = agreement(g.estimate, g.std_error, l, ve, 4000, rng)
            print(f"direct {law} oracle={mut}: emp {full[0]:.4f} cv {full[1]:.4f} "
                  f"(cv boot SD {cvsd:.4f}) z(emp-cv) {z:+.2f} -> {'FAIL' if abs(z) > 3.5 else 'pass'}")


def paired():
    from tests.studies import riesz_point as study, riesz_point_pilot as pilot
    from tests.studies import riesz_sizing as S
    t = pd.read_csv(pilot.DRAWS_CSV)
    pos, con = {}, {}
    for n in study.GATED_RUNGS:
        for e in study.SEPARATION_ESTIMANDS:
            for arm, tgt in (("D-Qwrong", pos), ("C-additive", con)):
                g = t[(t.n == n) & (t.arm == arm) & (t.estimand == e)].sort_values("replicate")
                tgt[(e, n)] = g.raw_error.to_numpy()
    lim = {k: study.ADDITIVE_LIMITS[k[0]] for k in pos}
    for k in pos:
        d, c = pos[k], con[k]
        tau = 0.5 * min(abs(c.mean()), lim[k])
        print(f"{k}: D-Qwrong mean {d.mean():+.5f} sd {d.std():.4f}; C-add mean {c.mean():+.5f}; "
              f"mean/tau {d.mean()/tau:.2f}; pilot-mean se/tau {d.std()/np.sqrt(len(d))/tau:.2f}")
    for R in (3200, 8000, 10000, 12000, 14000, 16000, 40000, 10**7):
        print(R, S.paired_separation(pos, con, lim, R, seed=study.RESAMPLING_SEED))
    # cell-only probability for ey1 n=1000 and the asymptote
    k = ("ey1", 1000)
    for R in (12000, 10**7):
        print("ey1/1000 alone", R, S.paired_separation({k: pos[k]}, {k: con[k]}, {k: lim[k]}, R,
                                                         seed=study.RESAMPLING_SEED))


def wo(path):
    from tests.studies import riesz_weak_overlap as study, riesz_weak_overlap_pilot as pilot
    law = L.overlap_law("moderate")
    tr = L.arm_truths(law)
    sd_eff = np.sqrt(tr["var_ate"] / 2000)
    d = pd.read_json(path, lines=True)
    for arm, g in d.groupby("arm"):
        g = g.sort_values("r")
        cov = (np.abs(g.estimate - g.truth) / g.se < norm.ppf(0.975)).to_numpy()
        blocks = cov[: 1200].reshape(6, 200).mean(axis=1)
        print(f"fresh {arm}: coverage {cov.mean():.4f} over {len(cov)}; 200-draw blocks {np.round(blocks, 3)}")
    orc = d.groupby("r").oracle.first()
    print(f"fresh oracle-term coverage (|L-psi|<1.96 sd_eff): {(np.abs(orc - tr['ate']) < 1.96 * sd_eff).mean():.4f}")
    p = pd.read_csv(pilot.DRAWS_CSV)
    p = p[p.rung == "moderate"].sort_values(["arm", "replicate"])
    reps = sorted(p.replicate.unique())
    lin = []
    for r in reps:
        fr = law.draw(study.N, stream_seed(study.STUDY, pilot.STREAM, "moderate", int(r)))
        lin.append(tr["ate"] + phi_rows(law, fr, tr)["ate"].mean())
    lin = np.array(lin)
    print(f"pilot (200) oracle-term coverage: {(np.abs(lin - tr['ate']) < 1.96 * sd_eff).mean():.4f}; "
          f"SD(L)/sd_eff {lin.std(ddof=1)/sd_eff:.3f}")
    rng = np.random.default_rng(2)
    for arm, g in p.groupby("arm"):
        g = g.sort_values("replicate")
        full, z, cvsd = agreement(g.estimate, g.std_error, lin, tr["var_ate"], 2000, rng)
        cover = g.covered.mean()
        e = g.estimate.to_numpy() - g.truth.to_numpy()
        se = g.std_error.to_numpy()
        # coverage the interval would have if the error were the oracle term
        orc_cov = (np.abs(lin - tr["ate"]) / se < 1.959964).mean()
        print(f"pilot {arm}: coverage {cover:.3f}, emp ratio {full[0]:.3f}, cv ratio {full[1]:.3f} "
              f"(SD {cvsd:.3f}); oracle-term coverage with the arm's SE {orc_cov:.3f}; "
              f"corr(err, L) {np.corrcoef(e, lin - tr['ate'])[0,1]:.3f}")
    # chance of a <= 0.915 200-draw block at p = 0.94 and the minimum of six blocks
    from scipy.stats import binom
    print("P(cov<=0.915 | 200, 0.94)", binom.cdf(183, 200, 0.94), " P(<=0.905)", binom.cdf(181, 200, 0.94))


def power():
    # SE leg at the declared R with the pilot CV bootstrap SD (P = 1,200): pass prob vs true ratio
    for study, R, s in (("riesz-direct", 4000, 0.0095), ("riesz-point", 12000, 0.0050)):
        sR = s * np.sqrt(1200 / R)
        half = 2.576 * sR
        for true in (0.90, 0.92, 0.93, 0.94, 0.95, 0.97):
            cv = norm.cdf((1.07 - half - true) / sR) - norm.cdf((0.93 + half - true) / sR)
            se_emp = 0.0195 * np.sqrt(1200 / R)
            h2 = 2.576 * se_emp
            em = norm.cdf((1.07 - h2 - true) / se_emp) - norm.cdf((0.93 + h2 - true) / se_emp)
            cover = 2 * norm.cdf(1.959964 * true) - 1
            print(f"{study} R={R} true {true:.2f}: P(pass) cv {cv:.3f} empirical {em:.3f}; "
                  f"normal coverage {cover:.4f}")


if __name__ == "__main__":
    {"var": var_check, "witness": witness, "paired": paired, "power": power,
     "pooled": lambda: None}.get(
        sys.argv[1], lambda: wo(sys.argv[2]))()


def pooled_mutations():
    """The pooled-row variance check against the two mutated oracles and a 4% var_eff error."""
    big = 1_000_000
    for name, law in (("NA", L.NA), ("DL-point", L.DL_POINT), ("DL-mar", L.DL_MAR),
                      ("WO moderate", L.overlap_law("moderate"))):
        t = L.arm_truths(law)
        fr = law.draw(big, 13579)
        out = []
        for mut in (None, "drop_residual", "flip_control"):
            p = phi_rows(law, fr, t, mut)["ate"]
            out.append(f"{mut}: {p.var() / t['var_ate']:.3f}")
        print(f"{name:12s} Var(phi_coded)/var_eff  " + "; ".join(out) + "  (SE about 0.0015)")
    dt = L.dose_truths()
    fr = L.draw_dose(big, 13579)
    print("DL-mtp       " + "; ".join(
        f"{m}: {dose_rows(fr, dt['smooth'], m).var() / dt['var_smooth']:.3f}"
        for m in (None, "drop_residual", "flip_control")))


if __name__ == "__main__" and sys.argv[1] == "pooled":
    pooled_mutations()

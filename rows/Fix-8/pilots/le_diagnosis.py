# Fix-8 diagnosis of the untrimmed LTMLE/SDR under-coverage on law LE (option-ratio-trim study).
#
# Run from a worktree of cleverly-tmle at claude/project-thread-vd8dst (d13f18e) with its own venv,
# one BLAS thread:
#   OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
#     .venv/bin/python <this file> run <outdir> [jobs]     # per-draw rows -> <outdir>/draws.parquet
#     .venv/bin/python <this file> summarize <outdir>       # tables printed to stdout
#     .venv/bin/python <this file> eif                       # exact EIF variance, two ways
#     .venv/bin/python <this file> run <outdir> [jobs] 1 draws_k1.parquet   # n = 2000 only
#     .venv/bin/python <this file> weights <outdir>         # weight-tail tables
#
# The weight columns are the cumulative ratio 1 / prod(g c) of the always-treat followers (zero
# elsewhere): estimated from the fit (max_w, q99_w, mean_w2) and from the true mechanisms
# (true_*).  The first full run (2026-11-13) wrote the cumulative probability prod(g c) into the
# estimated columns by mistake; its true_* columns are right, and draws_k1.parquet re-runs n = 2000
# with the corrected columns (same seeds, so psi and se are identical).
#
# The law, learners and fit configuration are the study's own (tests/studies/_option_trim_law.py):
# settings ltmle/sdr_in_sample_right_untrimmed and ltmle/sdr_in_sample_right_trim95.
# n = 2000 reads the study's own seed stream (sample_seed), so its first 1600 draws are the
# committed run's draws; the other n read seed 10_000_000 * k + replicate.
import sys
import warnings
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy.integrate import quad
from scipy.stats import norm

warnings.simplefilter("ignore")

from tests.studies import _option_trim_law as law  # noqa: E402

SETTINGS = (
    "ltmle_in_sample_right_untrimmed",
    "sdr_in_sample_right_untrimmed",
    "ltmle_in_sample_right_trim95",
    "sdr_in_sample_right_trim95",
)
BASE_N = 2000
PLAN = {1: 2000, 2: 2000, 4: 2000, 8: 2000, 16: 1000}  # multiple of n -> draws


def seed_of(k: int, rep: int) -> int:
    if k == 1:
        from tests.studies.option_ratio_trim_properties import sample_seed

        return int(sample_seed(rep))
    return 10_000_000 * k + rep


def one(task):
    k, rep = task
    n = BASE_N * k
    frame = law.draw(n, seed_of(k, rep))
    true_cum = np.cumprod(law.true_ratios(frame), axis=1)[:, -1]
    follow = (
        (frame["A1"] == 1.0) & (frame["C1"] == 1.0) & (frame["A2"] == 1.0) & (frame["C2"] == 1.0)
    ).to_numpy()
    rows = []
    for name in SETTINGS:
        result = law.fit(frame, name)
        est = result.estimates[law.ESTIMAND]
        fit = result.fits[law.REGIMEN]
        # ``fit.cumulative`` is the bounded cumulative probability prod(g c) (of the trimmed
        # ratio on a trimmed fit); the clever covariate at the last node is its reciprocal on
        # the followers.
        cum = np.where(follow, 1.0 / np.asarray(fit.cumulative, dtype=float)[:, -1], 0.0)
        trimmed = "trim" in name and "untrimmed" not in name
        se = float(est.plugin_std_error if trimmed else est.std_error)
        rows.append(
            dict(
                k=k,
                n=n,
                rep=rep,
                setting=name,
                psi=float(est.psi),
                se=se,
                max_w=float(cum.max()),
                q99_w=float(np.quantile(cum[cum > 0], 0.99)),
                true_max_w=float(true_cum.max()),
                true_q99_w=float(np.quantile(true_cum[true_cum > 0], 0.99)),
                mean_w2=float(np.mean(cum**2)),
                true_mean_w2=float(np.mean(true_cum**2)),
                threshold=float(fit.trim_threshold) if fit.trim_threshold is not None else np.nan,
            )
        )
    return rows


def run(outdir: str, jobs: int, ks: tuple[int, ...] = tuple(PLAN), name: str = "draws.parquet") -> None:
    tasks = [(k, rep) for k, draws in PLAN.items() if k in ks for rep in range(draws)]
    # Big n first so the pool tail is short.
    tasks.sort(key=lambda t: -t[0])
    with Pool(jobs) as pool:
        out = pool.map(one, tasks, chunksize=4)
    pd.DataFrame([r for rows in out for r in rows]).to_parquet(f"{outdir}/{name}")


# --------------------------------------------------------------------------- exact EIF variance
def eif_variance_analytic() -> float:
    """Var D for D = Q1 - psi + R1 (Q2 - Q1) + R2 (Y - Q2), integrated over W by quadrature.

    R1 = A1 C1 / (g1 c), R2 = R1 A2 C2 / (g2 c); Q2 = 0.2 + 0.6 W + 0.15 L2 under A1 = A2 = 1;
    Q1 = 0.26 + 0.645 W.  The three terms are orthogonal.
    """
    term0 = 0.645**2 / 12.0

    def integrand(w):
        g1c = float(law.p_treatment_1(w) * law.p_retention(w))
        p = float(law.p_covariate(w, 1.0))
        t1 = 0.15**2 * p * (1 - p) / g1c
        t2 = 0.0
        for l2, pl in ((1.0, p), (0.0, 1 - p)):
            g2c = float(law.p_treatment_2(w, l2, 1.0) * law.p_retention(w))
            m = float(law.p_outcome(w, l2, 1.0, 1.0))
            t2 += pl * m * (1 - m) / (g1c * g2c)
        return t1 + t2

    return term0 + quad(integrand, 0.0, 1.0, epsabs=1e-13, epsrel=1e-12)[0]


def eif() -> None:
    v = eif_variance_analytic()
    print(f"analytic EIF variance {v:.6f}  sd {np.sqrt(v):.6f}")
    for name in SETTINGS:
        lim = law.exact_limit(name)
        print(f"{name}: exact-limit estimate {lim.estimate:.6f}, curve sd {lim.curve_sd:.6f}")
    # Monte Carlo check at 4e6 draws with the true D.
    fr = law.draw(4_000_000, 12345)
    w = fr["W"].to_numpy()
    a1, c1 = fr["A1"].to_numpy(), fr["C1"].to_numpy()
    l2 = np.nan_to_num(fr["L2"].to_numpy())
    y = np.nan_to_num(fr["Y"].to_numpy())
    r = law.true_ratios(fr)
    R1, R2 = r[:, 0], r[:, 0] * r[:, 1]
    q1 = 0.26 + 0.645 * w
    q2 = 0.2 + 0.6 * w + 0.15 * l2
    d = q1 - law.TRUTH + R1 * (q2 - q1) + R2 * (y - q2)
    print(f"Monte Carlo (4e6) EIF variance {d.var():.4f}, mean {d.mean():.5f}, max R2 {R2.max():.1f}")


# ------------------------------------------------------------------------------- summarize
def summarize(outdir: str) -> None:
    d = pd.read_parquet(f"{outdir}/draws.parquet")
    sd_eif = np.sqrt(eif_variance_analytic())
    z = norm.ppf(0.975)
    out = []
    for (setting, n), g in d.groupby(["setting", "n"]):
        R = len(g)
        err = g.psi - law.TRUTH
        sd = err.std(ddof=1)
        cover = (err.abs() <= z * g.se).mean()
        oracle = (err.abs() <= z * sd_eif / np.sqrt(n)).mean()
        emp = (err.abs() <= z * sd).mean()
        out.append(
            dict(
                setting=setting.replace("_in_sample_right", ""),
                n=n,
                R=R,
                coverage=cover,
                cov_se=np.sqrt(cover * (1 - cover) / R),
                cov_oracleSE=oracle,
                cov_empSD=emp,
                se_ratio=g.se.mean() / sd,
                rmsSE_ratio=np.sqrt((g.se**2).mean()) / sd,
                std_bias=err.mean() / sd,
                n_var=n * sd**2,
                n_meanSE2=n * (g.se**2).mean(),
                eif_var=sd_eif**2,
                corr_absErr_se=np.corrcoef(err.abs(), g.se)[0, 1],
                skew=((err - err.mean()) ** 3).mean() / sd**3,
                max_w=g.max_w.max(),
                med_max_w=g.max_w.median(),
                med_q99_w=g.q99_w.median(),
            )
        )
    t = pd.DataFrame(out).sort_values(["setting", "n"])
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 40)
    print(t.round(4).to_string(index=False))
    # Coverage by tercile of the draw's max estimated cumulative weight (untrimmed fits).
    print("\ncoverage of untrimmed fits by within-n tercile of the draw's max estimated weight")
    rows = []
    for (setting, n), g in d[d.setting.str.contains("untrimmed")].groupby(["setting", "n"]):
        g = g.copy()
        g["tercile"] = pd.qcut(g.max_w.rank(method="first"), 3, labels=["low", "mid", "high"])
        err = g.psi - law.TRUTH
        g["cov"] = err.abs() <= z * g.se
        g["ratio"] = g.se / (sd_eif / np.sqrt(n))
        for tq, h in g.groupby("tercile", observed=True):
            rows.append(
                dict(setting=setting.split("_")[0], n=n, tercile=tq, coverage=h["cov"].mean(),
                     mean_se_over_eif=h.ratio.mean(), max_w_med=h.max_w.median())
            )
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    # Part 3: the trimmed fits on the same draws.
    print("\nsame draws, untrimmed vs trimmed at 0.95: sampling SD, and coverage with each SE")
    rows = []
    for n, g in d.groupby("n"):
        for est in ("ltmle", "sdr"):
            u = g[g.setting == f"{est}_in_sample_right_untrimmed"].set_index("rep")
            tr = g[g.setting == f"{est}_in_sample_right_trim95"].set_index("rep")
            eu, et = u.psi - law.TRUTH, tr.psi - law.TRUTH
            rows.append(
                dict(est=est, n=n,
                     sd_untrim_rootn=np.sqrt(n) * eu.std(), sd_trim_rootn=np.sqrt(n) * et.std(),
                     cov_untrim=(eu.abs() <= z * u.se).mean(),
                     cov_trim_plugin=(et.abs() <= z * tr.se).mean(),
                     cov_trim_with_untrimSE=(et.abs() <= z * u.se).mean(),
                     cov_trim_empSD=(et.abs() <= z * et.std()).mean(),
                     trim_bias_sd=et.mean() / et.std(),
                     trim_plugin_rootn=np.sqrt(n) * tr.se.mean(),
                     med_max_w_trim=tr.max_w.median())
            )
    print(pd.DataFrame(rows).round(4).to_string(index=False))


# ------------------------------------------------------------------------------ weight tail
def weights(outdir: str) -> None:
    """Coverage of the untrimmed fits by the draw's weight tail, and the trim's threshold."""
    z = norm.ppf(0.975)
    sd_eif = np.sqrt(eif_variance_analytic())
    pd.set_option("display.width", 250)
    d = pd.read_parquet(f"{outdir}/draws.parquet")
    d = d[d.setting.str.contains("untrimmed")].copy()
    d["err"] = d.psi - law.TRUTH
    d["cov"] = d.err.abs() <= z * d.se
    d["se_over_eif"] = d.se / (sd_eif / np.sqrt(d.n))
    d["abs_z_oracle"] = d.err.abs() / (sd_eif / np.sqrt(d.n))
    # The first full run has no true_mean_w2; its tail measure is the sample's largest true weight.
    tail = "true_mean_w2" if "true_mean_w2" in d else "true_max_w"
    print(f"untrimmed fits by within-n tercile of the sample's {tail}")
    rows = []
    for (setting, n), g in d.groupby(["setting", "n"]):
        g = g.copy()
        g["t"] = pd.qcut(g[tail].rank(method="first"), 3, labels=["low", "mid", "high"])
        for t, h in g.groupby("t", observed=True):
            rows.append(dict(est=setting.split("_")[0], n=n, tercile=t, coverage=h["cov"].mean(),
                             se_over_eif=h.se_over_eif.mean(),
                             rms_err_over_eif=np.sqrt((h.abs_z_oracle**2).mean()),
                             max_w=h.true_max_w.median(), q99_w=h.true_q99_w.median()))
    print(pd.DataFrame(rows).round(3).to_string(index=False))
    print(f"\ncorrelation over draws of se / eif-se, and of |error|, with the sample's {tail}")
    print(d.groupby(["setting", "n"]).apply(lambda g: pd.Series(dict(
        se=np.corrcoef(g.se_over_eif, g[tail])[0, 1],
        abs_err=np.corrcoef(g.err.abs(), g[tail])[0, 1]))).round(3).to_string())
    try:
        k1 = pd.read_parquet(f"{outdir}/draws_k1.parquet")
    except FileNotFoundError:
        return
    print("\nn = 2000, estimated weights (corrected columns)")
    print(k1.groupby("setting")[["max_w", "q99_w", "mean_w2", "true_max_w", "true_mean_w2",
                                 "threshold"]].median().round(3).to_string())
    u = k1[k1.setting.str.contains("untrimmed")].copy()
    u["cov"] = (u.psi - law.TRUTH).abs() <= z * u.se
    u["t"] = u.groupby("setting").max_w.transform(
        lambda x: pd.qcut(x.rank(method="first"), 3, labels=False))
    print(u.groupby(["setting", "t"]).agg(coverage=("cov", "mean"), max_w=("max_w", "median"),
                                          se=("se", "mean")).round(4).to_string())


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        ks = tuple(int(k) for k in sys.argv[4].split(",")) if len(sys.argv) > 4 else tuple(PLAN)
        name = sys.argv[5] if len(sys.argv) > 5 else "draws.parquet"
        run(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4, ks, name)
    elif cmd == "weights":
        weights(sys.argv[2])
    elif cmd == "summarize":
        summarize(sys.argv[2])
    elif cmd == "eif":
        eif()

"""Read the X58 pilot parts: SE ratios, coverage, failure rates, and the replicate budgets.

Budgets follow the arm-pooled predictive rule (project memory, study design lessons): each
estimand's true SE ratio ~ N(pilot ratio, s^2 + tau80^2), where s is the pilot ratio's
bootstrap SD and tau80 the 80% upper bound of the between-estimand SD within the cell. The
budget is the smallest multiple of 400 whose family-wise pass probability (all gated rows of
all gated cells, by Monte Carlo over the predictive law) is at least 0.95. The pass rule is
the harness's calibration rule (calibration_pass_probability).
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import chi2, norm

from tests.studies import oat_parametric_quadrature as quad
from tests.studies import oat_per_arm_laws as laws
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, os.environ.get("X58_PILOT_PARTS", "parts"))
Z = float(norm.ppf(0.975))


def _with_ratios(truth: dict[str, float]) -> dict[str, float]:
    p0, p1 = truth["ey0"], truth["ey1"]
    out = dict(truth)
    out["logrr"] = float(np.log(p1 / p0))
    out["logor"] = float(np.log(p1 / (1 - p1)) - np.log(p0 / (1 - p0)))
    return out


def _quad_truth(fit: quad.PopulationFit, star: bool = False) -> dict[str, float]:
    p = fit.psi_star if star else fit.psi_0
    return _with_ratios({"ey0": float(p[0]), "ey1": float(p[1]), "ate": float(p[1] - p[0])})


def truths() -> dict[str, dict[str, float]]:
    binary = _with_ratios({k: laws.BINARY_ACTIVE.truth()[k] for k in ("ey0", "ey1", "ate")})
    null = _with_ratios({k: laws.BINARY_NULL.truth()[k] for k in ("ey0", "ey1", "ate")})
    bounded = {k: 2.0 + 8.0 * binary[k] for k in ("ey0", "ey1")}
    bounded["ate"] = 8.0 * binary["ate"]
    return {
        "binary_active__n1500": binary,
        "ladder__n500": binary,
        "ladder__n2000": binary,
        "ladder__n8000": binary,
        "auto_bounds__n1500": binary,
        "power__n700": binary,
        "sharp_null__n1000": null,
        "shared_prognosis__n1500": _quad_truth(quad.population_fit(quad.SHARED_PROGNOSIS)),
        "kappa_cubic__n1500": _quad_truth(quad.population_fit(quad.U_SHAPED)),
        "kappa_linear__n1500": _quad_truth(quad.population_fit(quad.U_SHAPED, degree=1)),
        "bounds_active__n1500": _quad_truth(
            quad.population_fit(quad.STEEP, nodes=50, bounds=(0.05, 0.95))
        ),
        "bounded_outcome__n1500": bounded,
        "pseudo_true__n1500": _quad_truth(
            quad.population_fit(quad.BINARY_ACTIVE, covariates=(1, 2)), star=True
        ),
    }


GATED = {
    "binary_active__n1500": ("ey0", "ey1", "ate"),
    "ladder__n500": ("ey0", "ey1", "ate"),
    "ladder__n2000": ("ey0", "ey1", "ate"),
    "ladder__n8000": ("ey0", "ey1", "ate"),
    "shared_prognosis__n1500": ("ate", "logrr", "logor"),
    "kappa_cubic__n1500": ("ey0", "ey1", "ate"),
    "kappa_linear__n1500": ("ey0", "ey1", "ate"),
    "bounds_active__n1500": ("ey0", "ey1", "ate"),
    "auto_bounds__n1500": ("ey0", "ey1", "ate"),
    "bounded_outcome__n1500": ("ey0", "ey1", "ate"),
    "pseudo_true__n1500": ("ey0", "ey1", "ate"),
}


def ratio_and_sd(psi: np.ndarray, se: np.ndarray, rng: np.random.Generator) -> tuple[float, float]:
    ratio = float(np.mean(se) / np.std(psi, ddof=1))
    boots = []
    for _ in range(400):
        idx = rng.integers(0, psi.size, psi.size)
        boots.append(np.mean(se[idx]) / np.std(psi[idx], ddof=1))
    return ratio, float(np.std(boots, ddof=1))


def main() -> None:
    rng = np.random.default_rng(0)
    truth = truths()
    rows = []
    predictive: list[tuple[str, str, float, float, float, float, float]] = []
    for name in truth:
        path = os.path.join(PARTS, f"{name}.csv")
        if not os.path.exists(path):
            continue
        frame = pd.read_csv(path, keep_default_na=False)
        refused = frame["refused"].astype(str) != ""
        ok = frame[~refused].copy()
        for col in ("min_rcond", "outer", "mismatch"):
            ok[col] = ok[col].astype(float)
        failed = (ok["min_rcond"] < 1e-12) | (ok["mismatch"] > 1e-10) | (ok["converged"].astype(str) != "True")
        print(
            f"\n{name}: draws {len(frame)} refused {refused.mean():.4f} stack-failure "
            f"{failed.mean():.4f} outer-binding draws {(ok['outer'] > 0).mean():.3f} "
            f"max mismatch {ok['mismatch'].max():.1e} min rcond {ok['min_rcond'].min():.2e} "
            f"clipped {ok['clipped0'].astype(float).mean():.3f},{ok['clipped1'].astype(float).mean():.3f} "
            f"sec/draw {ok['seconds'].astype(float).mean():.3f}"
        )
        good = ok[~failed]
        ratios = []
        for key in ("ey0", "ey1", "ate", "logrr", "logor"):
            if f"psi_{key}" not in good or key not in truth[name]:
                continue
            psi = good[f"psi_{key}"].astype(float).to_numpy()
            se = good[f"se_{key}"].astype(float).to_numpy()
            ratio, sd = ratio_and_sd(psi, se, rng)
            cover = float(np.mean(np.abs(psi - truth[name][key]) <= Z * se))
            bias = float((psi.mean() - truth[name][key]) / psi.std(ddof=1))
            noise = float(se.std(ddof=1) / se.mean())
            line = f"  {key:<6} ratio {ratio:.4f} (sd {sd:.4f}) cover {cover:.4f} std-bias {bias:+.3f} se-noise {noise:.3f}"
            if f"shipped_{key}" in good:
                shipped = good[f"shipped_{key}"].astype(float).to_numpy()
                line += f" shipped ratio {np.mean(shipped) / psi.std(ddof=1):.4f}"
            if key == "ate":
                nocross = good["se_ate_nocross"].astype(float).to_numpy()
                line += f" no-cross ratio {np.mean(nocross) / psi.std(ddof=1):.4f}"
                rej = float(np.mean(np.abs(psi) > Z * se))
                line += f" reject {rej:.4f} sqrt(n) sd {psi.std(ddof=1) * np.sqrt(int(name.split('__n')[1])):.4f}"
            print(line)
            if key in GATED.get(name, ()):
                ratios.append((key, ratio, sd, bias, noise))
                rows.append(dict(cell=name, key=key, ratio=ratio, sd=sd, cover=cover, bias=bias))
        if name == "shared_prognosis__n1500":
            p0 = good["psi_ey0"].astype(float).to_numpy()
            p1 = good["psi_ey1"].astype(float).to_numpy()
            mc = float(np.cov(p0, p1)[0, 1])
            print(f"  cov(psi0, psi1) MC {mc:.3e} reported {good['cov01'].astype(float).mean():.3e}")
        if ratios:
            values = np.array([r[1] for r in ratios])
            sds = np.array([r[2] for r in ratios])
            k = len(values)
            if k > 1:
                upper = float(np.var(values, ddof=1) * (k - 1) / chi2.ppf(0.2, k - 1))
                tau80 = float(np.sqrt(max(upper - np.mean(sds**2), 0.0)))
            else:
                tau80 = 0.0
            for key, ratio, sd, bias, noise in ratios:
                predictive.append((name, key, ratio, sd, tau80, bias, noise))
    draws = np.random.default_rng(1)

    def family(rows: list[tuple], replicates: int, sims: int = 300) -> float:
        probs = []
        for _ in range(sims):
            total = 1.0
            for _name, _key, ratio, sd, tau, bias, noise in rows:
                true = draws.normal(ratio, np.sqrt(sd**2 + tau**2))
                coverage = float(norm.cdf(Z * true - bias) - norm.cdf(-Z * true - bias))
                total *= calibration_pass_probability(
                    replicates, true_se_ratio=true, coverage=coverage, se_noise=noise
                )
            probs.append(total)
        return float(np.mean(probs))

    pooled = os.environ.get("X58_POOLED_TAU") == "1"
    if pooled:
        values = np.array([row[2] for row in predictive])
        sds = np.array([row[3] for row in predictive])
        k = values.size
        upper = float(np.var(values, ddof=1) * (k - 1) / chi2.ppf(0.2, k - 1))
        tau = float(np.sqrt(max(upper - np.mean(sds**2), 0.0)))
        print(f"\nstudy-pooled tau80 over {k} gated rows: {tau:.4f} (row ratio sd {np.std(values, ddof=1):.4f}, mean pilot sd {np.sqrt(np.mean(sds**2)):.4f})")
        predictive = [(a, b, c, d, tau, f, g) for a, b, c, d, _e, f, g in predictive]
    print("\nper-cell budgets (family over the cell's gated rows, pass >= 0.95):")
    for name in GATED:
        rows_cell = [row for row in predictive if row[0] == name]
        if not rows_cell:
            continue
        found = None
        for replicates in range(400, 32001, 400):
            p = family(rows_cell, replicates)
            if p >= 0.95:
                found = (replicates, p)
                break
        best = max((family(rows_cell, r), r) for r in (2000, 4000, 8000, 16000))
        print(f"  {name}: {found} ; at 2k/4k/8k/16k best {best[0]:.3f} at R={best[1]}")
    sys.stdout.flush()


if __name__ == "__main__":
    main()

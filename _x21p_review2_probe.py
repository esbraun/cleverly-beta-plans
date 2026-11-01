"""Review-2 probe for the adaptive-iptw-pairing design (X21 pairing plan rev 2).

P1. On the pilot's worst c_l3_crossfit replicates (rt30 samples), compare R drtmle's targeted
    estimate (from _x21p_r2/probe_r.R) with the design test's numpy transcription of drtmle's
    loop (tests/unit/test_adaptive_iptw_pairing_design.py::_drtmle) and with a variant that
    tilts every fold's design the package's way (slab: fold k's training rows moved along fold
    k's own covariate), to locate the divergence.
"""
import sys, warnings
import numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.special import expit, logit
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.unit import test_adaptive_iptw_pairing_design as dt
from tests.studies import adaptive_iptw_laws as laws

warnings.simplefilter("ignore")
R = {(16, 0): 0.712044, (16, 1): 0.352291, (16, 2): 0.546338, (13, 1): 0.376388, (0, 1): 0.344114}
b = pd.read_csv("/home/user/cleverly-beta-plans/_x21p_r2/cl3_blocks.csv")
c = pd.read_csv("/tmp/claude-0/rt30/cleverly.csv")
LAB = {0: "high", 1: "low", 2: "mid"}


def slab_loop(g, ind, y, folds, degree, lower, max_iter=100):
    """Package-style: fold k's design = g tilted along fold k's own Qr_k/g (one pooled eps)."""
    K = folds.max() + 1
    slab = np.tile(g, (K, 1))
    def fit_all(slab):
        qk = np.empty_like(slab)
        for k in range(K):
            tr = (folds != k) & (ind == 1)
            m = laws.DesignBasisGLM(degree).fit(slab[k][tr][:, None], y[tr])
            qk[k] = m.predict(slab[k][:, None])
        return qk
    qk = fit_all(slab)
    rows = np.arange(len(g))
    prod_g = slab[folds, rows]; prod_q = qk[folds, rows]
    it = 0
    while abs(np.mean(prod_q / prod_g * (ind - prod_g))) > 1e-8 and it < max_iter:
        it += 1
        cov, off = prod_q / prod_g, logit(prod_g)
        eps = brentq(lambda e: np.sum(cov * (ind - expit(off + e * cov))), -50, 50, xtol=1e-14)
        slab = np.maximum(expit(logit(slab) + eps * qk / slab), lower)
        qk = fit_all(slab)
        prod_g = slab[folds, rows]; prod_q = qk[folds, rows]
    return float(np.mean(ind / prod_g * y)), it


for (rep, arm), r_est in R.items():
    f = b[(b.replicate == rep)]
    perm = np.argsort(f["position"].to_numpy())
    folds = dt._drtmle_folds(perm, 10)
    A, Y = f["A"].to_numpy(), f["Y"].to_numpy()
    ind = ((A == arm) & ~np.isnan(Y)).astype(float)
    y = np.nan_to_num(Y)
    g = f[f"gn_a{arm}"].to_numpy(); lower = float(f[f"lb_a{arm}"].iloc[0])
    deg = dt._effective(g, ind, 3)
    emu = dt._drtmle(g, ind, y, folds, deg, lower, one_step=False)
    pkg_emu, it = slab_loop(g, ind, y, folds, deg, lower)
    row = c[(c.scenario == "c_l3_crossfit") & (c.replicate == rep) & (c.estimand == f"ey[{LAB[arm]}]")].iloc[0]
    se = row.std_error
    print(f"rep {rep} arm {LAB[arm]} deg {deg}: R {r_est:.6f} numpy-drtmle {emu:.6f} "
          f"(R-numpy {(r_est-emu)/se:+.3f} SE) | package {row.estimate:.6f} slab-emulation {pkg_emu:.6f} "
          f"(pkg-slab {(row.estimate-pkg_emu)/se:+.3f} SE, {it} rounds) | pkg-R {(row.estimate-r_est)/se:+.3f} SE")

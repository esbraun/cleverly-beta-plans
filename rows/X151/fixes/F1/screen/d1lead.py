"""X151-F1 plan rev 5: the lead rule re-read on D1's unit files (D1 seeds; Tw not stored).

  python d1lead.py RESULTS_DIR [lead|nomode]

RESULTS_DIR is D1's `d1/results/` (the shards' unit files).

Tw stand-in: never rejects on laws with independent rows given the covariates (iid, cv, cvp,
LTMLE iid, JK1, mix6, attc); the ANOVA pretest (fp < 0.001) on the others. Readings use the NaN
fix (zero-filled outside the mask), the ATT under the grid label (never supported), and the
conservative-side clause (V3 == today's variance to 1e-12 in every replicate)."""
import glob, math, os, sys, zlib
import numpy as np
from scipy import stats
D1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "d1")
sys.path.insert(0, D1)
import family as F, cells as C
import d1_select as S

RES = sys.argv[1]
CI = F.CANDIDATES.index(("V3c", "Ktest_css"))
KT = F._KIDX["Ktest_css"]; KR = F._KIDX["Krho_ik_V3"]; V3 = F.VARIANCES.index("V3")
MODE = sys.argv[2] if len(sys.argv) > 2 else "lead"


def ratio_interval(M, x, sup, kind):
    s = sup.astype(np.float32); n_b = M @ s
    if kind == "fixed":
        psi, se = x
        psi0 = np.where(sup, psi, 0.0); se0 = np.where(sup, se, 0.0)
        sp = M @ (s * psi0); sp2 = M @ (s * psi0 * psi0); ss2 = M @ (s * se0 * se0)
        var_b = (sp2 - sp * sp / n_b) / (n_b - 1)
        rb = np.sqrt(ss2 / n_b) / np.sqrt(var_b)
        pt = math.sqrt(np.mean(se[sup] ** 2)) / np.std(psi[sup], ddof=1)
    else:
        z0 = np.where(sup, x, 0.0)
        sz = M @ (s * z0); sz2 = M @ (s * z0 * z0)
        var_b = (sz2 - sz * sz / n_b) / (n_b - 1)
        rb = 1 / np.sqrt(var_b); pt = 1 / np.std(x[sup], ddof=1)
    lo, hi = np.nanquantile(rb, [0.005, 0.995])
    return float(pt), float(lo), float(hi)


def indep(name):
    return name.startswith(("iid_", "cv_", "cvp_", "ltmle_iid", "jk1"))


fails = []; rows = []
for cell in C.CELLS:
    name = cell["name"]
    files = sorted(glob.glob(os.path.join(RES, name, "*.npz")))
    zs = [np.load(f, allow_pickle=False) for f in files]
    z = {k: np.concatenate([q[k] for q in zs]) for k in zs[0].files if k != "meta"}
    ok = np.array([e == "" for e in z["errors"]])
    for j, est in enumerate(cell["estimands"]):
        psi = z["psi"][ok, j]; truth = z["truth"][ok, j]; R = psi.size
        lab = z["label"][ok, j, CI].astype(int); K = z["K"][ok, j]; var = z["var"][ok, j]
        err = np.abs(psi - truth); mcsd = np.std(psi, ddof=1)
        if est == "att":
            lab = np.minimum(lab, F.PLUGIN)
        if cell["kind"] == "jk1":
            hw = z["hw"][ok, j, CI].astype(float); se = z["lib_se"][ok, j]; df = z["lib_df"][ok, j]
            same = False
        else:
            v = var[:, V3]; kt = K[:, KT]; kr = K[:, KR]
            tw = np.zeros(R, bool) if indep(name) else (z["fp"][ok, j] < 0.001)
            if MODE == "nomode":
                tw[:] = False
            kdf = np.where(tw, np.minimum(kt, kr), kt)
            df = np.maximum(kdf - 2, 1.0)
            tref = (np.floor(kt + 0.5) < 40) | (np.floor(kdf + 0.5) < 40)
            df = np.where(tref, df, np.inf)
            crit = np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df), df, 1)), 1.959964)
            se = np.sqrt(v)
            hw = np.where(lab > 0, crit * se, np.nan)
            libv = z["lib_var"][ok, j]
            same = bool(np.all(np.abs(v - libv) <= 1e-12 * np.abs(libv)))
        cov = np.where(np.isfinite(hw), err <= hw, False)
        sup = lab == F.SUPPORTED; share = sup.mean(); nsup = int(sup.sum())
        kind = "random" if cell["random_size"] else "fixed"
        M = S.boot_counts(R, zlib.crc32(f"{name}|{est}".encode()))
        pl = lab == F.PLUGIN
        plc = cov[pl].mean() if pl.any() else np.nan
        if kind == "fixed":
            x = (psi, np.where(np.isfinite(se), se, np.nan))
        else:
            tt = np.where(np.isfinite(df), stats.t.cdf((psi - truth) / se, np.where(np.isfinite(df), df, 1)),
                          stats.norm.cdf((psi - truth) / se))
            x = stats.norm.ppf(np.clip(tt, 1e-15, 1 - 1e-15))
        line = f"{name:22s} {est:24s} R={R:5d} sup {share:.3f} ({nsup:5d}) plug-in {plc:.3f} "
        if cell["R"] >= 4000 and share >= 0.95:
            allm = np.ones(R, bool) & (np.isfinite(x[1]) if kind == "fixed" else np.isfinite(x))
            pt, lo, hi = ratio_interval(M, x, allm, kind)
            clo, chi = S.cp(int(cov.sum()), R)
            cal = 0.93 <= lo and hi <= 1.07; cons = 1 < lo <= 1.07; fs = lo <= 1 <= hi and chi >= 0.95
            g1 = lo >= 0.93 and clo >= 0.92 and (cal or cons or fs)
            rd = "calibrated" if cal else "conservative" if cons else "fs-red" if fs else "red"
            today = same and lo > 1.07 and clo >= 0.92
            verdict = "pass" if g1 else ("today's (clause)" if today else "FAIL")
            line += f"2a cov {cov.mean():.3f} ({clo:.3f}) SEr {pt:.3f} ({lo:.3f}, {hi:.3f}) {rd} -> {verdict}"
            if verdict == "FAIL":
                fails.append(line)
        elif nsup >= 100:
            m2 = sup & (np.isfinite(x[1]) if kind == "fixed" else np.isfinite(x))
            pt, lo, hi = ratio_interval(M, x, m2, kind)
            cs = cov[sup]; clo, chi = S.cp(int(cs.sum()), cs.size)
            okb = chi >= 0.935 and hi >= 0.93
            line += f"2b cov {cs.mean():.3f} (hi {chi:.3f}) SEr {pt:.3f} (hi {hi:.3f}) -> {'pass' if okb else 'FAIL'}"
            if nsup < 400:
                line += " [n<400]"
            if not okb:
                fails.append(line)
        else:
            line += f"not read (cov sup {cov[sup].mean() if nsup else np.nan:.3f})"
        line += f" hw/sd {np.median(hw[sup]) / mcsd if nsup else np.nan:.2f}"
        rows.append(line)
print("\n".join(rows))
print("\nFAILURES:", len(fails))
print("\n".join(fails))

"""X151-F1 plan rev 5: the lead rule (review finding 1's fix) on cand5.py's pilot pickles.

  python rank6.py PICKLEDIR [cell ...]

Reuses rank5.read (V3 from the stored per-cluster sums, Tw's p-value, the stored counts). Rules,
each with V3 and the dominance condition I <= 1.07 on `supported`:

  lead        label count Ktest_css (K0, or the arm count where the arm gate fires); K < 3
              withheld; df count Kdf = min(Ktest, Krho_ik) where Tw rejects at 0.001, else Ktest;
              reference t(max(Kdf - 2, 1)) when floor(Kdf + .5) < 40, else normal. The label never
              reads Tw.
  lead/W      as lead, but the interval is withheld where floor(Kdf + .5) < 3 (F3's L1 on the
              df count): a pretest-dependent withholding, a declared comparator.
  lead/0.01   as lead with Tw at 0.01 (control).
  F3          plan-fable's rule: label and df on Kdf (the label reads Tw); F3/0.01 with Tw at 0.01.
  rT (rev 4)  label Ktest; df min(K - 2, Krho_ik - 1) where the ANOVA pretest rejects.
  no mode     label and df on Ktest.
  today       V0 with the raw J.

Per rule: supported share, withheld share, coverage of the supported replicates and their SE
ratio, coverage over all replicates (withheld = miss), the plug-in coverage of the replicates that
are not supported, the median supported half-width over the Monte Carlo SD, and, for the lead,
the supported coverage split by Tw's outcome.
"""
import glob
import os
import sys

import numpy as np
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rank5 as R5  # noqa: E402

KI = R5.KI
VI = R5.VI


def rule(z, name):
    K = z["K"]; kt = K[:, KI["Ktest_css"]]; kr = K[:, KI["Krho_ik_V3"]]; n = kt.size
    v3 = z["v3"]; cond = z["I"] <= 1.07; wh = np.zeros(n, bool)
    if name == "today":
        kl = K[:, KI["raw"]]; kdf = kl; v = z["var"][:, VI["V0"]]; cond = np.ones(n, bool); dfmin = -np.inf
        df = kdf - 2
    elif name in ("lead", "lead/W", "lead/0.01"):
        lvl = 0.01 if name == "lead/0.01" else 0.001
        kl = kt; kdf = np.where(z["pw"] < lvl, np.minimum(kt, kr), kt); v = v3
        df = np.maximum(kdf - 2, 1.0)
        if name == "lead/W":
            wh = np.floor(kdf + 0.5) < 3
    elif name in ("F3", "F3/0.01"):
        lvl = 0.01 if name == "F3/0.01" else 0.001
        kl = np.where(z["pw"] < lvl, np.minimum(kt, kr), kt); kdf = kl; v = v3; df = kl - 2
    elif name == "rT (rev 4)":
        kl = kt; use = z["fp"] < 0.001; v = v3
        df = np.where(use, np.minimum(kt - 2, kr - 1), kt - 2)
        kdf = np.where(use, np.minimum(kt, kr), kt)
    elif name == "no mode":
        kl = kt; kdf = kt; v = v3; df = kt - 2
    tref = (np.floor(kl + 0.5) < 40) | (np.floor(kdf + 0.5) < 40)
    df = np.where(tref, df, np.inf)
    lab = np.where((kl < 3) | wh, 0, np.where((np.floor(kl + 0.5) >= z["floor"]) & cond, 2, 1))
    return lab, v, df


def crit(df):
    return np.where(np.isfinite(df), stats.t.ppf(0.975, np.where(np.isfinite(df) & (df > 0), df, 1)),
                    stats.norm.ppf(0.975))


RULES = ("today", "no mode", "rT (rev 4)", "F3", "F3/0.01", "lead", "lead/W", "lead/0.01")


def table(name, res):
    for e, z in res.items():
        err = np.abs(z["psi"] - z["truth"]); sd = z["psi"].std(ddof=1); n = err.size
        K = z["K"]
        print(f"{name}/{e} R={n} floor {np.median(z['floor']):.0f} | median Ktest {np.median(K[:, KI['Ktest_css']]):.1f} "
              f"Krho_ik {np.median(K[:, KI['Krho_ik_V3']]):.1f} I {np.median(z['I']):.3f} | Tw rejects {np.mean(z['pw'] < 0.001):.3f} "
              f"(0.01: {np.mean(z['pw'] < 0.01):.3f}) | SE ratio V3 {np.sqrt(np.mean(z['v3'])) / sd:.3f}")
        for rn in RULES:
            lab, v, df = rule(z, rn)
            ok = np.isfinite(v) & (lab > 0)
            hw = np.where(ok, crit(df) * np.sqrt(np.where(ok, v, 1)), np.nan)
            cov = np.where(ok, err <= hw, False)
            sup = lab == 2; pl = lab == 1
            cs = cov[sup].mean() if sup.any() else np.nan
            rs = np.sqrt(np.mean(v[sup & ok])) / z["psi"][sup & ok].std(ddof=1) if (sup & ok).sum() > 2 else np.nan
            line = (f"   {rn:11s} sup {sup.mean():.3f} wh {np.mean(lab == 0):.3f} | cov sup {cs:.3f} SEr sup {rs:.3f} | "
                    f"cov all {cov.mean():.3f} | plug-in cov {cov[pl].mean() if pl.any() else np.nan:.3f} | "
                    f"hw/sd sup {np.nanmedian(hw[sup]) / sd if sup.any() else np.nan:.2f}")
            if rn == "lead" and sup.any():
                rj = z["pw"] < 0.001
                a = sup & rj; b = sup & ~rj
                line += (f" | Tw rej: {cov[a].mean() if a.any() else np.nan:.3f} ({a.sum()}), "
                         f"not: {cov[b].mean() if b.any() else np.nan:.3f} ({b.sum()})")
            print(line)


if __name__ == "__main__":
    d = sys.argv[1]
    names = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(d, "*.pkl")))
    for nm in names:
        table(nm, R5.read(os.path.join(d, nm + ".pkl")))

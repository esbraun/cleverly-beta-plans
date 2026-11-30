"""The control-variate SE ratio of a pilot (R1 plan rev 7, 5.1).

The empirical SD of an estimate over R draws has Monte Carlo SD about SD / sqrt(2R), which at a
1,200-draw pilot is 0.02 on the SE ratio. The oracle linear term L = psi_0 + P_n phi_0 (phi_0 the
exact efficient influence curve) has known variance var_eff / n, and est - L is small, so

    SD_cv^2 = var_eff / n + Var(est - L) + 2 Cov(est - L, L - psi_0)

estimates the estimator's variance with Monte Carlo SD several times smaller. The pilot draws
are regenerated from their seed streams (no fit). Bootstrap SDs over 1,000 resamples.

    cvratio.py point          # riesz-point pilot, A-both and D-both at n = 2,000, ate and log rr
    cvratio.py direct         # riesz-direct calibration pilot, DL-point, DL-mar, DL-na at n = 4,000
    cvratio.py wo FILE        # the rev-7 WO diagnosis (diag.py), moderate rung
    cvratio.py na FILE        # the rev-7 NA diagnosis (diag.py)
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd

from tests.studies import _riesz_laws as L
from tests.studies.evidence.seeds import stream_seed


def oracle_terms(law: L.ArmLaw, frame: pd.DataFrame, truths: dict) -> dict[str, float]:
    w1, w2, w3 = (frame[c].to_numpy() for c in ("W1", "W2", "W3"))
    a = frame["A"].to_numpy()
    y = np.nan_to_num(frame["Y"].to_numpy())
    seen = frame["R"].to_numpy() if "R" in frame else np.ones(len(a))
    g = law.g(w1, w2, w3)
    q1, q0 = law.q(1.0, w1, w2, w3), law.q(0.0, w1, w2, w3)
    p1, p0 = law.pi(1.0, w1, w2, w3), law.pi(0.0, w1, w2, w3)
    phi1 = a * seen / (g * p1) * (y - q1) + q1 - truths["ey1"]
    phi0 = (1 - a) * seen / ((1 - g) * p0) * (y - q0) + q0 - truths["ey0"]
    return {
        "ate": float(np.mean(phi1 - phi0)),
        "rr": float(np.mean(phi1 / truths["ey1"] - phi0 / truths["ey0"])),
    }


def ratios(est, se, lin, var_eff, n, rng, boot=1000):
    est, se, lin = map(np.asarray, (est, se, lin))
    def one(i):
        e, l = est[i], lin[i]
        r = e - l
        sd_emp = e.std(ddof=1)
        var_cv = var_eff / n + r.var(ddof=1) + 2 * np.cov(r, l)[0, 1]
        return se[i].mean() / sd_emp, se[i].mean() / np.sqrt(var_cv), sd_emp / np.sqrt(var_eff / n)
    full = one(np.arange(len(est)))
    b = np.array([one(rng.integers(0, len(est), len(est))) for _ in range(boot)])
    return full, b.std(axis=0, ddof=1)


def show(name, full, sd):
    print(f"{name:28s} empirical ratio {full[0]:.4f} (boot SD {sd[0]:.4f})  "
          f"control-variate ratio {full[1]:.4f} (boot SD {sd[1]:.4f})  SD/eff {full[2]:.4f}")


def point() -> None:
    from tests.studies import riesz_point as study
    from tests.studies import riesz_point_pilot as pilot
    t = pd.read_csv(pilot.DRAWS_CSV)
    t = t[(t.n == 2000) & t.arm.isin(["A-both", "D-both"])]
    truths = L.arm_truths(study.LAW)
    lin = {}
    for r in sorted(t.replicate.unique()):
        frame = study.LAW.draw(2000, stream_seed(study.STUDY, pilot.STREAM, 2000, int(r)))
        lin[r] = oracle_terms(study.LAW, frame, truths)
    rng = np.random.default_rng(0)
    for (arm, est), g in t.groupby(["arm", "estimand"]):
        if est not in ("ate", "rr"):
            continue
        g = g.sort_values("replicate")
        l = np.array([lin[r][est] for r in g.replicate]) + g.truth.to_numpy()
        full, sd = ratios(g.estimate, g.std_error, l, truths[f"var_{est}"], 2000, rng)
        show(f"riesz-point {arm} {est}", full, sd)


def dose_oracle(frame: pd.DataFrame, psi: float) -> float:
    """psi_0 + P_n phi_0 of the P-smooth mean on DL-mtp."""
    a, w1, w3, y = (frame[c].to_numpy() for c in ("A", "W1", "W3", "Y"))
    phi = L.ratio("smooth", a, w1, w3) * (y - L.dose_mean(a, w1, w3)) + L.dose_mean(
        L.smooth_map(a), w1, w3) - psi
    return float(psi + phi.mean())


def direct() -> None:
    from tests.studies import riesz_direct as study
    from tests.studies import riesz_direct_pilot as pilot
    t = pd.read_csv(pilot.DRAWS_CSV)
    t = t[t.pilot == "calibration"]
    rng = np.random.default_rng(0)
    dt = L.dose_truths()
    g = t[t.law == "dl_mtp"].sort_values("replicate")
    lin = [dose_oracle(study.draw("dl_mtp", 4000, stream_seed(study.STUDY, pilot.STREAMS["calibration"], "dl_mtp", 4000, int(r))), dt["smooth"]) for r in g.replicate]
    full, sd = ratios(g.estimate, g.std_error, lin, dt["var_smooth"], 4000, rng)
    show("riesz-direct dl_mtp smooth", full, sd)
    t = t[t.law.isin(["dl_point", "dl_mar", "dl_na"])]
    for law, g in t.groupby("law"):
        lw = study.ARM_LAWS[law]
        truths = L.arm_truths(lw)
        g = g.sort_values("replicate")
        lin = []
        for r in g.replicate:
            frame = study.draw(law, 4000, stream_seed(study.STUDY, pilot.STREAMS["calibration"], law, 4000, int(r)))
            lin.append(oracle_terms(lw, frame, truths)["ate"] + truths["ate"])
        full, sd = ratios(g.estimate, g.std_error, lin, truths["var_ate"], 4000, rng)
        show(f"riesz-direct {law}", full, sd)


def diag(path: str, law: L.ArmLaw, n: int) -> None:
    d = pd.read_json(path, lines=True)
    truths = L.arm_truths(law)
    rng = np.random.default_rng(0)
    for arm, g in d.groupby("arm"):
        full, sd = ratios(g.estimate, g.se, g.oracle, truths["var_ate"], n, rng)
        show(f"{path.split('/')[-1]} {arm}", full, sd)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "point":
        point()
    elif mode == "direct":
        direct()
    elif mode == "wo":
        diag(sys.argv[2], L.overlap_law("moderate"), 2000)
    elif mode == "na":
        diag(sys.argv[2], L.NA, 4000)

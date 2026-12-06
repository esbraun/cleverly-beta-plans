"""X168 probe 12: wide-layout survival, hazard routes against iterated mean with saturated cell-mean
learners in sample (both are then the nonparametric g-formula, so they agree exactly):
(a) held baseline treatment with a covariate after baseline, (b) treatment at three nodes,
(c) treatment at three nodes with a covariate after baseline, (d) two causes on (b)."""
import warnings
import numpy as np, pandas as pd
from cleverly import CausalStudy, RegimeMean, LongitudinalTreatment
from cleverly.datasets import make_point_survival
from _cells import CellMean, CellClf
warnings.simplefilter("ignore")

def law(n, seed, tv, causes=1):
    rng = np.random.default_rng(seed)
    W = rng.integers(0, 2, n).astype(float)
    alive = np.ones(n, bool); obs = np.ones(n, bool); L = rng.integers(0, 2, n).astype(float); Aprev = np.zeros(n)
    cols = {"W": W}
    for k in range(1, 4):
        if tv and k > 1:
            L = np.where(alive & obs, (rng.random(n) < 0.3 + 0.3 * Aprev + 0.2 * W).astype(float), np.nan)
            cols[f"L{k}"] = L
        Lk = np.nan_to_num(L) if tv and k > 1 else 0
        A = np.where(alive & obs, (rng.random(n) < 0.3 + 0.3 * W + 0.2 * Lk).astype(float), np.nan)
        cols[f"A{k}"] = A
        C = np.where(alive & obs, (rng.random(n) < 0.9 - 0.1 * W).astype(float), np.nan)
        cols[f"C{k}"] = C
        obs = obs & (C == 1)
        p = 0.08 + 0.08 * W - 0.05 * np.nan_to_num(A) + 0.06 * Lk
        if causes == 1:
            Y = np.where(obs, np.where(alive, (rng.random(n) < p).astype(float), 1.0), np.nan)
            cols[f"Y{k}"] = Y; alive = alive & (Y != 1)
        else:
            u = rng.random(n)
            R = np.where(obs, np.where(alive, (u < p).astype(float), np.nan), np.nan)
            Dd = np.where(obs, np.where(alive, ((u >= p) & (u < p + 0.05 + 0.05 * W)).astype(float), np.nan), np.nan)
            # once an event happened, keep the indicator of the cause that occurred
            cols[f"R{k}"] = R; cols[f"D{k}"] = Dd
            alive = alive & ~((R == 1) | (Dd == 1))
        Aprev = np.nan_to_num(A)
    f = pd.DataFrame(cols)
    if causes == 2:
        # absorbing: after an event, carry the indicators forward
        for k in range(2, 4):
            for c in "RD":
                prev = f[f"{c}{k-1}"]
                f.loc[prev == 1, f"{c}{k}"] = 1.0
                other = "D" if c == "R" else "R"
                f.loc[f[f"{other}{k-1}"] == 1, f"{c}{k}"] = 0.0
    else:
        for k in range(2, 4):
            f.loc[f[f"Y{k-1}"] == 1, f"Y{k}"] = 1.0
    return f

def compare(label, frame, design, regimens, hazard_kw):
    base = dict(outcome_learner=CellMean(), pseudo_learner=CellMean(), treatment_learner=CellClf(), censoring_learner=CellClf(), cross_fit=False)
    try:
        im = CausalStudy(frame, design=design).estimate(RegimeMean(regimens, horizons=(1, 2, 3)), **base)
        hz = CausalStudy(frame, design=design).estimate(RegimeMean(regimens, horizons=(1, 2, 3)), **{**{k: v for k, v in base.items() if k != "pseudo_learner" or "L2" in frame}, "outcome_learner": CellClf(), "survival_model": "hazard", **hazard_kw})
    except Exception as exc:
        print(f"[{label}] {type(exc).__name__}: {str(exc)[:300]}"); return
    d = max(abs(im[k].psi - hz[k].psi) for k in im.estimates)
    dse = max(abs(im[k].std_error - hz[k].std_error) / im[k].std_error for k in im.estimates)
    print(f"[{label}] max |hazard - iterated mean| = {d:.2e}; max rel SE diff = {dse:.2e}; labels {sorted({hz[k].support.label for k in hz.estimates})}")

f = make_point_survival(n=3000, seed=3, n_times=3, time_varying=True, layout="wide")[0]
d = LongitudinalTreatment(outcome=("Y1", "Y2", "Y3"), treatment="A", baseline=("W1", "W2"), time_varying=((), ("L2",), ("L3",)), censoring=("C1", "C2", "C3"))
compare("(a) held + L, one_step", f, d, {"arm1": 1, "arm0": 0}, {"targeting": "one_step"})
for tv, lab in ((False, "(b) 3 nodes"), (True, "(c) 3 nodes + L")):
    f = law(4000, 1, tv)
    d = LongitudinalTreatment(outcome=("Y1", "Y2", "Y3"), treatment=("A1", "A2", "A3"), baseline=("W",), time_varying=((), ("L2",), ("L3",)) if tv else None, censoring=("C1", "C2", "C3"))
    for targ in ("iterative", "one_step"):
        compare(f"{lab}, {targ}", f, d, {"always": 1, "never": 0}, {"targeting": targ})
f = law(4000, 2, False, causes=2)
d = LongitudinalTreatment(outcome={"relapse": ("R1", "R2", "R3"), "death": ("D1", "D2", "D3")}, treatment=("A1", "A2", "A3"), baseline=("W",), censoring=("C1", "C2", "C3"))
for targ in ("iterative", "one_step"):
    compare(f"(d) 3 nodes, two causes, {targ}", f, d, {"always": 1, "never": 0}, {"targeting": targ})

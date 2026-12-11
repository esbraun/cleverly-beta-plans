"""X164 p05: observation weights, clusters and replicate designs on SDR (repeated outcome).

Run from the cleverly-tmle root.  Checks (T1/T14 "against a hand computation"):
- weights scale invariance (exact): weights x10 moves no estimate or SE;
- the cluster-robust variance equals the hand sum over cluster totals of the stored curve;
- the JK1 replicate variance equals (J-1)/J sum_r t_r^2, t_r = mean(m_r * IC), from the stored
  curve (the linearized identity of docs/technical-reference/replicate-weights.md).
"""
from __future__ import annotations

import warnings

import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly import ReplicateDesign, Repeated
from cleverly.datasets import make_longitudinal_repeated
from cleverly.longitudinal import SDR
from cleverly.longitudinal.data import LongitudinalData

warnings.simplefilter("ignore")
Y = Repeated(["Y1", "Y2", "Y3"])
ROLES = dict(treatment=["A1", "A2", "A3"], baseline=["W"], time_varying=[[], ["L2"], ["L3"]],
             censoring=["C1", "C2", "C3"])
REG = {"always": 1, "never": 0}


def model(**kw):
    kw.setdefault("n_folds", 1)
    return SDR(REG, reference="never", outcome_learner=LogisticRegression(max_iter=1000),
               pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000),
               censoring_learner=LogisticRegression(max_iter=1000), random_state=1, **kw)


frame, _ = make_longitudinal_repeated(n=1600, seed=11)
rng = np.random.default_rng(0)
frame["wt"] = rng.uniform(0.5, 2.0, len(frame))
J = 40
frame["psu"] = np.arange(len(frame)) % J

for nf in (1, 5):
    a = model(n_folds=nf).fit(frame, outcome=Y, weights="wt", **ROLES)
    f2 = frame.assign(wt=frame.wt * 10)
    b = model(n_folds=nf).fit(f2, outcome=Y, weights="wt", **ROLES)
    gp = max(abs(a.estimates[k].psi - b.estimates[k].psi) for k in a.estimates)
    gs = max(abs(a.estimates[k].std_error - b.estimates[k].std_error) for k in a.estimates)
    print(f"n_folds={nf} weights x10: max |psi gap| {gp:.2e}, max |SE gap| {gs:.2e}")

    c = model(n_folds=nf).fit(frame, outcome=Y, id="psu", **ROLES)
    worst = 0.0
    for k, e in c.estimates.items():
        ic = np.asarray(e.influence_curve, dtype=float)
        n = ic.size
        totals = np.bincount(frame["psu"].to_numpy(), weights=ic)
        hand = np.sum(totals ** 2) / n ** 2
        hand_corr = hand * J / (J - 1)
        worst = max(worst, min(abs(e.std_error ** 2 / hand - 1), abs(e.std_error ** 2 / hand_corr - 1)))
    print(f"n_folds={nf} clusters J={J}: worst relative gap of SE^2 to the hand cluster variance "
          f"(with or without J/(J-1)): {worst:.2e}")

    cols = []
    for r in range(J):
        name = f"rep{r}"
        frame[name] = np.where(frame.psu == r, 0.0, frame.wt * J / (J - 1))
        cols.append(name)
    data = LongitudinalData.from_frame(frame, outcome=Y, weights="wt",
                                       replicates=ReplicateDesign(columns=tuple(cols), type="JK1"),
                                       id="psu", **ROLES)
    d = model(n_folds=nf).fit(data)
    worst = 0.0
    for k, e in d.estimates.items():
        ic = np.asarray(e.influence_curve, dtype=float)
        n = ic.size
        m = frame[cols].to_numpy() / frame["wt"].to_numpy()[:, None]
        t = (m * ic[:, None]).sum(axis=0) / n
        t0 = ic.sum() / n
        hand = (J - 1) / J * np.sum((t - t0) ** 2)
        worst = max(worst, abs(e.std_error ** 2 / hand - 1))
    print(f"n_folds={nf} JK1 replicates J={J}: worst relative gap of SE^2 to the hand replicate variance {worst:.2e};"
          f" labels {sorted({e.support.label for e in d.estimates.values()})}")

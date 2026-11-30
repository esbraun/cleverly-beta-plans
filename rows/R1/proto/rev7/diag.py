"""Rev-7 diagnosis of the freeze-1 pilot readings (R1 plan rev 7, 5.1).

Fits several arms on the same draws and records, per draw and arm, the ATE estimate, its
reported SE and the oracle first-order term psi_0 + P_n phi_0 (phi_0 the true efficient
influence curve). The SD of ``estimate - oracle`` is the second-order noise of the arm.

Run from the r1-studies worktree with PYTHONPATH=<worktree>/src:<worktree> and OMP threads 1:

    diag.py na    R OUT     # NA, n = 4,000: D-flex, D-glm, A-flex, A-glm
    diag.py wo    R OUT     # WO moderate, n = 2,000: analytic and direct with correct GLMs
    diag.py sum   OUT       # summary table
"""

from __future__ import annotations

import json
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd

from tests.studies import _riesz_laws as L
from tests.studies import riesz_study_tools as T

SEED0 = 77_000_000

ARMS = {
    "na": (
        L.NA,
        4_000,
        {
            "D-flex": T.Arm("D-flex", "flex", "direct"),
            "D-glm": T.Arm("D-glm", "na_correct", "direct"),
            "A-flex": T.Arm("A-flex", "flex", "analytic", "na_correct"),
            "A-glm": T.Arm("A-glm", "na_correct", "analytic", "na_correct"),
        },
    ),
    "wo": (
        L.overlap_law("moderate"),
        2_000,
        {
            "analytic": T.Arm("analytic", "pl_correct", "analytic", "pl_correct"),
            "direct": T.Arm("direct", "pl_correct", "direct"),
        },
    ),
}


def oracle(law: L.ArmLaw, frame: pd.DataFrame, psi: float) -> float:
    w1, w2, w3 = (frame[c].to_numpy() for c in ("W1", "W2", "W3"))
    a, y = frame["A"].to_numpy(), frame["Y"].to_numpy()
    g = law.g(w1, w2, w3)
    q1, q0 = law.q(1.0, w1, w2, w3), law.q(0.0, w1, w2, w3)
    qa = np.where(a == 1, q1, q0)
    h = a / g - (1 - a) / (1 - g)
    return float(psi + np.mean(h * (y - qa) + q1 - q0 - psi))


def one(args: tuple[str, int]) -> list[dict]:
    mode, r = args
    law, n, arms = ARMS[mode]
    truth = L.arm_truths(law)["ate"]
    frame = law.draw(n, SEED0 + r)
    orc = oracle(law, frame, truth)
    rows = []
    for name, arm in arms.items():
        res = T.fit_arm(arm, frame, r, estimands=("ate",))
        row = T.inference_row(res.estimates["ate"], truth, False)
        rows.append(
            {"mode": mode, "r": r, "arm": name, "truth": truth, "oracle": orc,
             "estimate": row["estimate"], "se": row["std_error"]}
        )
    return rows


def run(mode: str, reps: int, out: str) -> None:
    done = set()
    if os.path.exists(out):
        with open(out) as fh:
            done = {json.loads(line)["r"] for line in fh}
    todo = [(mode, r) for r in range(reps) if r not in done]
    with Pool(4) as pool, open(out, "a") as fh:
        for rows in pool.imap_unordered(one, todo, chunksize=4):
            for row in rows:
                fh.write(json.dumps(row) + "\n")
            fh.flush()


def summary(out: str) -> None:
    d = pd.read_json(out, lines=True)
    for (mode, arm), g in d.groupby(["mode", "arm"]):
        law, n, _ = ARMS[mode]
        eff = np.sqrt(L.arm_truths(law)["var_ate"] / n)
        e = g.estimate - g.truth
        o = g.oracle - g.truth
        resid = g.estimate - g.oracle
        sd = e.std(ddof=1)
        cover = (np.abs(e) / g.se < 1.959964).mean()
        print(
            f"{mode} {arm:7s} R={len(g)} bias/sd {e.mean()/sd:+.3f} sd/eff {sd/eff:.3f} "
            f"se/eff {np.sqrt((g.se**2).mean())/eff:.3f} se/sd {np.sqrt((g.se**2).mean())/sd:.3f} "
            f"cov {cover:.3f} | oracle sd/eff {o.std(ddof=1)/eff:.3f} "
            f"resid sd/eff {resid.std(ddof=1)/eff:.3f} corr(resid,oracle) {np.corrcoef(resid, o)[0,1]:+.3f}"
        )
    # paired differences between arms (bootstrap of the SD ratio)
    rng = np.random.default_rng(0)
    for mode, g in d.groupby("mode"):
        p = g.pivot(index="r", columns="arm", values="estimate").dropna()
        t = g.groupby("r").truth.first().loc[p.index]
        names = list(p.columns)
        for a in names:
            for b in names:
                if a < b:
                    ea, eb = (p[a] - t).to_numpy(), (p[b] - t).to_numpy()
                    idx = rng.integers(0, len(ea), (2000, len(ea)))
                    rat = ea[idx].std(axis=1) / eb[idx].std(axis=1)
                    print(f"{mode} SD({a})/SD({b}) {ea.std()/eb.std():.3f} boot SD {rat.std():.3f}")


if __name__ == "__main__":
    if sys.argv[1] == "sum":
        summary(sys.argv[2])
    else:
        run(sys.argv[1], int(sys.argv[2]), sys.argv[3])

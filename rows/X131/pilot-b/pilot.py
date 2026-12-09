"""X131 Part B pilot: sample-split studentized local test of the censored PIT.

usage: python pilot.py <law> <mode oracle|fit> <reps> <seed0> <out.jsonl>
"""
import json
import sys
import time
import warnings

import numpy as np
from scipy.stats import norm
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression

sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.survival import _pit  # noqa: E402
from tests.studies import _survival_calibration_laws as laws  # noqa: E402
from tests.studies import survival_calibration_continuous as S  # noqa: E402

B = 10


def contributions(before, through, t, status, grid_end, curve):
    lo, hi, _ = _pit._intervals(before, through, t, status, grid_end, curve)
    return _pit.interval_bins(lo, hi, B)


def regressors():
    return {
        "hgb": lambda: HistGradientBoostingRegressor(
            max_iter=100, learning_rate=0.05, max_leaf_nodes=15, min_samples_leaf=40
        ),
        "lin": lambda: LinearRegression(),
    }


def split_test(c, X, rng, make, same=False):
    n = len(c)
    perm = rng.permutation(n)
    test, train = perm[: n // 2], perm[n // 2 :]
    if same:
        train = test
    w = 1.0 / B
    pred = np.empty((test.size, B))
    for k in range(B):
        model = make().fit(X[train], c[train, k])
        pred[:, k] = model.predict(X[test])
    f = ((c[test] - w) * (pred - w)).sum(axis=1)
    sd = f.std(ddof=1)
    if not sd > 0:
        return 0.0, 1.0
    t = np.sqrt(f.size) * f.mean() / sd
    return float(t), float(norm.sf(t))


def draw_cint(g, n, seed, comp=False):
    rng = np.random.default_rng(seed)
    L1 = rng.standard_normal(n); L2 = rng.standard_normal(n)
    L3 = rng.binomial(1, 0.5, n).astype(float)
    A = rng.binomial(1, laws.propensity(L1, L2, L3)).astype(float)
    e1, e2, ec = rng.exponential(size=(3, n))
    k = laws.SHAPE
    eta = 0.5 * L1 + laws._event_rest(A, L2, L3)
    t1 = (e1 / (laws.EVENT_SCALE * np.exp(eta))) ** (1.0 / k)
    scale = laws.CENSORING_SCALE["C"] * np.exp(laws._censoring_rest(A, L1))
    c = (ec / (scale * np.exp(0.4 * L2 + g * L1 * L2))) ** (1.0 / k)
    if comp:
        t2 = (e2 / (laws.COMPETING_SCALE * np.exp(laws._competing_eta(L1, L3)))) ** (1.0 / k)
    else:
        t2 = np.full(n, np.inf)
    tt = np.minimum(t1, t2)
    cause = np.where(t1 <= t2, 1, 2)
    obs = tt <= c
    import pandas as pd
    return pd.DataFrame({"time": np.where(obs, tt, c), "event": np.where(obs, cause, 0).astype(int), "A": A.astype(int), "L1": L1, "L2": L2, "L3": L3})


def main():
    law, mode, reps, seed0, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    regs = regressors()
    with open(out, "a") as fh:
        for r in range(reps):
            seed = seed0 + r
            if law.startswith("CINT"):
                comp = law.startswith("CINTc")
                frame = draw_cint(float(law.split(":")[1]), S.N, seed, comp)
                flaw = "Cc" if comp else "C"
            elif "@" in law:
                base, g = law.split("@")
                laws.INTERACTION = float(g)
                frame = laws.draw(base, S.N, seed)
                flaw = base
            else:
                frame = laws.draw(law, S.N, seed)
                flaw = law
            t = frame["time"].to_numpy(float)
            status = frame["event"].to_numpy(int)
            X = frame[[laws.TREATMENT, *laws.COVARIATES]].to_numpy(float)
            t0 = time.time()
            if mode == "oracle":
                grid_end, arrays = S.oracle_arrays(law, frame)
            else:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    res = S.fit(flaw, frame, seed)
                grid_end = float(res.record.grid_end)
                arrays = {run: S.fit_arrays(res, run) for run in ("survival", "censoring")}
            row = {"law": law, "mode": mode, "seed": seed, "fit_s": time.time() - t0}
            for run in ("survival", "censoring"):
                c = contributions(*arrays[run], t, status, grid_end, run)
                glob = _pit.pit_reading(*arrays[run], t, status, grid_end, run, B, 10)
                row[f"{run}_global_p"] = glob.p_value
                for name, make in regs.items():
                    rng = np.random.default_rng([seed, 7])
                    tt, p = split_test(c, X, rng, make)
                    row[f"{run}_{name}_t"] = tt
                    row[f"{run}_{name}_p"] = p
                rng = np.random.default_rng([seed, 9])
                row[f"{run}_perm_p"] = split_test(c, X[rng.permutation(len(X))], np.random.default_rng([seed, 7]), regs["hgb"])[1]
                if mode == "oracle":
                    rng = np.random.default_rng([seed, 7])
                    row[f"{run}_same_p"] = split_test(c, X, rng, regs["hgb"], same=True)[1]
            fh.write(json.dumps(row) + "\n")
            fh.flush()


if __name__ == "__main__":
    main()

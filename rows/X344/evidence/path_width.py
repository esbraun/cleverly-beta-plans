"""X344: the global path PIT's rejections of correct models, by the columns they build.

PYTHONPATH=<cleverly-tmle> python path_width.py OUT.csv LAW N KIND EXTRA DRAWS [JOBS]
LAW `LD` (six-node panel, ten-fold logistic node hazards) or `CT` (continuous time, two causes), as
in `longitudinal-calibration`. EXTRA independent normal baseline covariates join every design.
KIND: `main` (main terms), `inter` (CT only: treatment by every column) or `default` (CT only: the
default Cox library). LD fits the node hazards and retentions directly and reads the shipped clocks.
"""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import LongitudinalData
from cleverly.survival import _path_calibration, _pit
from cleverly.survival.cox import CoxHazard, default_library
from cleverly.survival.longitudinal import _Fit
from tests.studies import longitudinal_calibration as study, _longitudinal_calibration_laws as laws

OUT, LAW, N, KIND, EXTRA, DRAWS = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
JOBS = int(sys.argv[7]) if len(sys.argv) > 7 else 4
CELL = os.environ.get("CELL", "CF1")  # the CT cell whose law and estimator run
NAMES = [f"X{i}" for i in range(EXTRA)]

def ld_clocks(seed):
    drawn = study.draw("LD", N, 344_000_000 + seed)
    rng = np.random.default_rng([3442, seed, N, EXTRA])
    frame = pd.concat([drawn.frame, pd.DataFrame(rng.normal(size=(N, EXTRA)), columns=NAMES)], axis=1)
    columns = dict(drawn.columns); columns["baseline"] = [*columns["baseline"], *NAMES]
    data = LongitudinalData.from_frame(frame, **columns)
    folds = rng.permutation(N) % 10
    hazards, retention, width = np.zeros((N, data.n_times)), np.ones((N, data.n_times)), 0
    free = data.event_free_through; kept = data.uncensored_through
    for t in range(1, data.n_times + 1):
        X = np.asarray(data.history_design(t, include_current=True), float)
        width = max(width, X.shape[1] - 1)
        at = np.asarray(kept(t - 1) & free(t - 1), bool)
        stay = np.asarray(kept(t), bool)
        event = np.asarray(data.event)[:, t - 1].astype(bool)
        for out, rows, y in ((retention, at, stay), (hazards, at & stay, event)):
            for v in range(10):
                train, test = rows & (folds != v), folds == v
                m = LogisticRegression(C=np.inf, solver="newton-cholesky", max_iter=200).fit(X[train], y[train])
                ok = test & rows
                out[ok, t - 1] = m.predict_proba(X[ok])[:, 1]
    return _path_calibration.array_clocks(data, hazards, retention, np.ones(data.n_times, bool)), width

def ct_clocks(seed):
    drawn = study.draw(study.CELLS[CELL].law, N, 344_000_000 + seed)
    frame = drawn.frame
    rng = np.random.default_rng([3442, seed, N, EXTRA])
    ids = frame["id"].to_numpy(); _, unit = np.unique(ids, return_inverse=True)
    noise = rng.normal(size=(unit.max() + 1, EXTRA))[unit]
    frame = pd.concat([frame.reset_index(drop=True), pd.DataFrame(noise, columns=NAMES)], axis=1)
    est = study.ct_estimator(study.CELLS[CELL], seed)
    library = {"main": (CoxHazard("main"),), "inter": (CoxHazard("interaction"),), "default": default_library()}[KIND]
    est.hazard_library = est.visit_library = est.censoring_library = library
    columns = dict(laws.CT_COLUMNS); columns["baseline"] = [*columns["baseline"], *NAMES]
    data = study.ContinuousLongitudinalData.from_frame(frame, causes=est.causes, **columns)
    fit = _Fit(est, data); caps = fit._cap_fits()
    result = study._standin(data, est, fit._clock_rows(caps[max(fit.caps)]), tuple(fit.caps), True)
    p = data.baseline.shape[1] + data.covariates.shape[1] + 4
    return _path_calibration.continuous_longitudinal_clocks(result), p * (1 if KIND == "main" else 2)

def one(seed):
    row = dict(law=LAW, n=N, kind=KIND, extra=EXTRA, seed=seed)
    try:
        clocks, row["columns"] = (ld_clocks if LAW == "LD" else ct_clocks)(seed)
    except Exception as error:
        return row | {"error": repr(error)[:200]}
    for name, c in clocks.items():
        r = _pit.pit_reading(c.before, c.through, np.zeros_like(c.before), c.fired.astype(int), 1.0, "survival", groups=c.group, weights=c.weight)
        row |= {f"{name}_p": r.p_value, f"{name}_statistic": r.statistic, f"{name}_df": r.df}
    return row

if __name__ == "__main__":
    start, first = time.time(), int(os.environ.get("FIRST", "0"))
    with Pool(JOBS) as pool:
        rows = pd.DataFrame(pool.map(one, range(first, first + DRAWS), chunksize=2))
    rows.to_csv(OUT, index=False)
    bad = rows["error"].dropna() if "error" in rows else []
    text = f"{LAW} {CELL if LAW == 'CT' else ''} n={N} {KIND} extra={EXTRA} columns={rows.get('columns', pd.Series([np.nan])).max()} draws={len(rows)} err={len(bad)} {time.time()-start:.0f}s"
    for c in ("survival", "censoring", "visit"):
        if f"{c}_p" in rows:
            s = rows[f"{c}_statistic"] / rows[f"{c}_df"]; rate = (rows[f"{c}_p"] < .05).mean()
            text += f" | {c} {rate:.4f} ({(rate*(1-rate)/len(rows))**.5:.4f}) stat/df {s.mean():.3f} ({s.sem():.3f})"
    print(text, *list(bad)[:2], flush=True)

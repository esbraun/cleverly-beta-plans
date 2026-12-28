"""X344: the global censored PIT's rejections of correct Cox models, by the columns they build.

PYTHONPATH=<cleverly-tmle> python pit_width.py OUT.csv LAW N KIND D DRAWS [JOBS]
The laws, folds and reading are those of `survival-calibration-continuous`. Only the nuisance phase
of the fit runs (`_initial`): the reading takes its curves before any targeting, and pit_width.py
CHECK compares it with the full fit. KIND: `basis`, D main-terms columns, D - 3 of them bounded
functions of the three covariates; `noise`, D independent covariates, main terms; `inter`,
CoxHazard("interaction") on D / 2 covariates; `default`, the default library on D / 2 covariates.
"""
import os, sys, time, warnings
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool
from dataclasses import replace
import numpy as np, pandas as pd
from cleverly.survival import _pit, engine
from cleverly.survival.cox import CoxHazard, default_library
from tests.studies import _survival_calibration_laws as laws, survival_calibration_continuous as study

OUT, LAW, N, KIND, D, DRAWS = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
JOBS = int(sys.argv[7]) if len(sys.argv) > 7 else 4
SWITCH = os.environ.get("SWITCH")  # another size of a wrong law's switch
DRAWN = LAW if SWITCH is None else replace(laws.LAWS[LAW], size=float(SWITCH))
PRISTINE = engine.ContinuousSurvivalTMLE._initial

class Stop(Exception):
    pass

def grab(self, *a, **k):
    raise Stop(PRISTINE(self, *a, **k))

def frame_of(seed):
    frame = laws.draw(DRAWN, N, 344_000_000 + seed)
    p = D if KIND in ("basis", "noise") else D // 2
    rng = np.random.default_rng([344, seed, N, p])
    base = list(laws.COVARIATES)
    if KIND == "basis":
        omega = rng.normal(scale=12.0, size=(3, p - 3))
        extra = np.cos(frame[base].to_numpy(float) @ omega + rng.uniform(0, 2 * np.pi, size=p - 3))
    else:
        extra = rng.normal(size=(N, p - 3))
    names = [f"X{i}" for i in range(p - 3)]
    return pd.concat([frame, pd.DataFrame(extra, columns=names)], axis=1), [*base, *names]

def one(seed, full=False):
    frame, covariates = frame_of(seed)
    est = study.estimator(LAW, seed)
    if KIND in ("inter", "default"):
        est.hazard_library = est.censoring_library = (
            (CoxHazard("interaction"),) if KIND == "inter" else default_library())
    engine.ContinuousSurvivalTMLE._initial = PRISTINE if full else grab
    row = dict(law=LAW, n=N, kind=KIND, d=D, seed=seed)
    try:
        result = est.fit(frame, time="time", event="event", treatment=laws.TREATMENT, baseline=covariates)
        record = study.read_fit(result, frame, [study.MERGE_EVENTS], {})[0]
        return row | {f"{c}_{k}": record[f"{c}_{k}"] for c in study.RUNS for k in ("p", "statistic", "df")}
    except Stop as stop:
        i = stop.args[0]
    except Exception as error:
        return row | {"error": type(error).__name__}
    T, E = frame["time"].to_numpy(float), frame["event"].to_numpy(int)
    for c, b, t in (("survival", i.survival_before_time, i.survival_through_time),
                    ("censoring", i.retention_at_time, i.retention_through_time)):
        r = _pit.pit_reading(b, t, T, E, float(i.grid[-1]), c, last=study.TARGET_TIME[LAW])
        row |= {f"{c}_p": r.p_value, f"{c}_statistic": r.statistic, f"{c}_df": r.df, f"{c}_share": r.observed / r.n}
    return row

if __name__ == "__main__":
    if OUT == "CHECK":
        a, b = one(0), one(0, full=True)
        print({k: (a[k], b[k]) for k in b if k.endswith(("_p", "_statistic"))}); sys.exit()
    start, first = time.time(), int(os.environ.get("FIRST", "0"))
    with Pool(JOBS) as pool:
        rows = pd.DataFrame(pool.map(one, range(first, first + DRAWS), chunksize=4))
    rows.to_csv(OUT, index=False)
    text = f"{LAW} {SWITCH or ''} n={N} {KIND} d={D} draws={len(rows)} err={rows.get('error', pd.Series(dtype=str)).notna().sum()} {time.time()-start:.0f}s"
    for c in study.RUNS:
        s = rows[f"{c}_statistic"] / rows[f"{c}_df"]
        rate = (rows[f"{c}_p"] < .05).mean()
        text += f" | {c} {rate:.4f} ({(rate*(1-rate)/len(rows))**.5:.4f}) stat/df {s.mean():.3f} ({s.sem():.3f})"
    print(text, flush=True)

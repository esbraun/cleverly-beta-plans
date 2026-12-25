"""X328: the false-alarm rates of the censored PIT tests, global and local, as the covariates grow.

Run in a cleverly-tmle checkout and venv: PYTHONPATH=. python pit_size.py OUT.csv SECONDS JOBS LAW N P
The fit and the reading are those of `survival-calibration-continuous`
(tests/studies/survival_calibration_continuous.py), with P - 3 noise covariates that every
nuisance also fits. LAW is one of its size laws. `<curve>_p` is the global test and
`<curve>_local_p` the local one (default regressor), read from the same fit.
BASIS=1 adds P - 3 bounded functions of the three covariates, cos(W omega + phase), in place of
noise: the hazard models then hold P columns of three covariates, main terms included, so they
stay correct. The treatment model reads the columns too, and the tests do not read that model.
"""

import os
import sys
import time
import warnings

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
warnings.filterwarnings("ignore")
from multiprocessing import Pool

import numpy as np
import pandas as pd

from cleverly.survival import diagnostics
from tests.studies import _survival_calibration_laws as laws
from tests.studies import survival_calibration_continuous as study

OUT, SECONDS, JOBS, LAW = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
N, P = int(sys.argv[5]), int(sys.argv[6])
BASIS = os.environ.get("BASIS") == "1"


def one(seed):
    frame = laws.draw(LAW, N, 328_100_000 + seed)
    rng = np.random.default_rng([3283, seed, N, P])
    if BASIS:
        omega = rng.normal(scale=12.0, size=(3, P - 3))
        phase = rng.uniform(0.0, 2.0 * np.pi, size=P - 3)
        noise = np.cos(frame[list(laws.COVARIATES)].to_numpy(float) @ omega + phase)
    else:
        noise = rng.normal(size=(N, P - 3))
    names = [f"X{i}" for i in range(P - 3)]
    frame = pd.concat([frame, pd.DataFrame(noise, columns=names)], axis=1)
    result = study.estimator(LAW, seed).fit(
        frame, time="time", event="event", treatment=laws.TREATMENT,
        baseline=[*laws.COVARIATES, *names],
    )
    record = study.read_fit(result, frame, [study.MERGE_EVENTS], {})[0]
    row = dict(law=LAW, n=N, p=P, seed=seed)
    for run in study.RUNS:
        row |= {f"{run}_{k}": record[f"{run}_{k}"] for k in ("p", "statistic", "df")}
        row[f"{run}_local_p"] = diagnostics._local_reading(result, run, None, None).p_value
    return row


if __name__ == "__main__":
    start, seed, rows = time.time(), int(os.environ.get("FIRST_SEED", "0")), []
    with Pool(JOBS) as pool:
        while time.time() - start < SECONDS:
            rows += pool.map(one, range(seed, seed + JOBS))
            seed += JOBS
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("pit", LAW, N, P, "draws", seed, "seconds", round(time.time() - start))

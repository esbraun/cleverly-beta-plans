"""J2d stage 0, regimen and outcome variants at T = 4 (validation cells, outside the constant fit).

Usage: grid3.py N OUT.jsonl. Cases: a modified treatment policy on continuous nodes (Shift, 10
density bins), a learned regimen, a regimen working model (MSM), SDR and IPSI survival curves,
a three-level treatment and sample weights; the learned regimen at T = 2 (it takes two nodes).
Each variant is warmed once at 1,000 rows first. Same recording as grid2.py.
"""
import gc, json, sys, time, tracemalloc, warnings
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LinearRegression
sys.path.insert(0, ".")
from grid2_cases import settings, static, tilts  # noqa: E402
from tfix import make  # noqa: E402
from cleverly.interventions import Shift  # noqa: E402
from cleverly.longitudinal import IPSI, LTMLE, SDR, LearnedRegimen  # noqa: E402
from cleverly.msm import MSM  # noqa: E402

n, out = int(sys.argv[1]), sys.argv[2]
T = 4


def columns(tv, survival=False):
    return dict(outcome=[f"Y{t}" for t in range(1, T + 1)] if survival else "Y",
                treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"], time_varying=tv)


def case(name, n):
    frame, tv = make(n, T)
    cols = columns(tv)
    kw = settings(3)
    regimens, cls = static(2, T), LTMLE
    if name == "mtp":
        rng = np.random.default_rng([20261114, 2])
        prev = np.zeros(n)
        for t in range(1, T + 1):
            frame[f"A{t}"] = 0.4 * frame["W1"].to_numpy() + 0.3 * prev + rng.normal(size=n)
            prev = frame[f"A{t}"].to_numpy()
        frame["Y"] = rng.binomial(1, expit(-0.4 + 0.2 * prev + 0.3 * frame["W1"].to_numpy())).astype(float)
        regimens = {"natural": Shift(0.0, cap=None), "up": Shift(0.2, cap=None)}
        cols["continuous_treatment"] = cols["treatment"]
        kw["density_bins"] = 10
    elif name == "learned":
        frame, tv = make(n, 2)
        cols = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=tv)
        regimens = LearnedRegimen()
    elif name == "msm":
        def design(label, horizon, frame):
            return np.column_stack((np.ones(len(frame)), np.full(len(frame), {"always": 1.0, "never": 0.0}[label])))
        kw["msm"] = MSM(design=design, terms=("intercept", "arm"), design_kind="known")
    elif name in ("sdr_surv", "ipsi_surv"):
        frame, tv = make(n, T, survival=True)
        cols = columns(tv, survival=True)
        kw["horizons"] = list(range(1, T + 1))
        cls = SDR if name == "sdr_surv" else IPSI
        regimens = tilts(2) if name == "ipsi_surv" else regimens
    elif name == "three_level":
        rng = np.random.default_rng([20261114, 3])
        for t in range(1, T + 1):
            frame[f"A{t}"] = rng.integers(0, 3, size=n).astype(float)
        regimens = {"high": 2, "low": 0}
    elif name == "weights":
        frame["w"] = np.random.default_rng([20261114, 4]).uniform(0.5, 2.0, size=n)
        cols["weights"] = "w"
    return (lambda: cls(regimens, **kw).fit(frame, **cols)), cls


with open(out, "a") as fh:
    for name in ("mtp", "learned", "msm", "sdr_surv", "ipsi_surv", "three_level", "weights"):
        try:  # warm-up at 1,000 rows: imports and first-use caches stay outside the traced fit
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                case(name, 1000)[0]()
        except Exception:
            pass
        call, cls = case(name, n)
        gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        start = time.perf_counter(); status, err, result = "ok", None, None
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                result = call()
        except Exception as e:
            status, err = "refused", f"{type(e).__name__}: {str(e)[:300]}"
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1] - base
        del call
        gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop(); del result
        rec = dict(variant=name, cls=cls.__name__, T=T, n=n, status=status, error=err, peak=peak, retained=retained, seconds=seconds)
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(name, status, round(peak / 2**20, 1), round(retained / 2**20, 1), round(seconds, 1), (err or "")[:150], flush=True)

"""NaN cluster ids on the longitudinal container and CausalData.from_arrays (F3 scope)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from cleverly import CausalStudy, LongitudinalTreatment
from cleverly.data import CausalData
from cleverly.datasets import make_longitudinal
from _common import run
f, _ = make_longitudinal(n=400, seed=11)
f["c"] = (np.arange(400) % 40).astype(float); f.loc[:9, "c"] = np.nan
run("LongitudinalTreatment cluster with NaN ids", lambda: CausalStudy(f, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2"), cluster="c")).data.n_clusters if hasattr(CausalStudy, "x") else CausalStudy(f, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2"), cluster="c")).data)
rng = np.random.default_rng(0); ids = (np.arange(200) % 20).astype(float); ids[:5] = np.nan
run("CausalData.from_arrays id with NaN", lambda: CausalData.from_arrays(rng.normal(size=200), rng.integers(0, 2, 200), rng.normal(size=(200, 2)), id=ids).n_clusters)

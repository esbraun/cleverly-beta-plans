"""NaN cluster ids on TimeToEvent and MediatedTreatment designs (F3 scope beyond the two containers)."""
import warnings; warnings.filterwarnings("ignore")
import numpy as np
from cleverly import CausalStudy, TimeToEvent, MediatedTreatment
from cleverly.datasets import make_point_survival, make_binary_outcome
from _common import run
f, _ = make_point_survival(n=400, seed=4, n_times=4)
f["c"] = (np.arange(400) % 40).astype(float); f.loc[:4, "c"] = np.nan
run("TimeToEvent grid cluster NaN", lambda: CausalStudy(f, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), grid=(1, 2, 3, 4), cluster="c")).data)
run("TimeToEvent continuous cluster NaN", lambda: CausalStudy(f, design=TimeToEvent(time="time", event="event", treatment="A", baseline=("W1", "W2"), cluster="c")).data)
b, _ = make_binary_outcome(n=400, seed=1); b["M"] = np.random.default_rng(0).normal(size=400)
b["c"] = (np.arange(400) % 40).astype(float); b.loc[:4, "c"] = np.nan
run("MediatedTreatment cluster NaN", lambda: CausalStudy(b, design=MediatedTreatment(outcome="Y", treatment="A", mediators=("M",), adjustment=("W1", "W2"), cluster="c")).data)

"""Attribute the peak of one survival fit with tracemalloc (numpy reports its buffers)."""
import sys, json, tracemalloc, gc
import os
if os.environ.get("X137_SRC"): sys.path.insert(0, os.environ["X137_SRC"])
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
import numpy as np
from harness import data as hd
from harness.learners import l0
import cleverly; print("cleverly from", cleverly.__file__)

n = int(sys.argv[1]); p = int(sys.argv[2]) if len(sys.argv) > 2 else 100
frame, truth = hd.make("longitudinal", n=n, p=p, categorical="codes", n_truth=1000)
design = cleverly.LongitudinalTreatment(**dict(truth.design))
est = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
kw = dict(outcome_learner=l0("classification"), pseudo_learner=l0("regression"),
          treatment_learner=l0("classification"), censoring_learner=l0("classification"), random_state=0)
study = cleverly.CausalStudy(frame, design=design)
gc.collect()
tracemalloc.start(12)
tracemalloc.reset_peak()
base = tracemalloc.get_traced_memory()[0]
# capture snapshot at peak: poll by monkeypatching is hard; use reset/peak and a sampling hook
import threading
best = {"size": 0, "snap": None}
stop = False
def sampler():
    import time
    while not stop:
        cur = tracemalloc.get_traced_memory()[0]
        if cur > best["size"] * 1.02:
            best["size"] = cur
            best["snap"] = tracemalloc.take_snapshot()
        time.sleep(0.05)
t = threading.Thread(target=sampler, daemon=True); t.start()
res = study.estimate(est, **kw)
stop = True; t.join()
peak = tracemalloc.get_traced_memory()[1]
tracemalloc.stop()
import hashlib
print(res.summary())
import pandas as pd
bl=frame[list(truth.design["baseline"])]
hist=pd.get_dummies(bl,drop_first=True).shape[1]+sum(len(b) for b in truth.design.get("time_varying",()))+len(truth.design["treatment"])
design_bytes = 8 * n * (hist + 1)
print(f"n={n} traced_peak_above={((peak-base)/1e6):.1f}MB designs={(peak-base)/design_bytes:.1f} sampled={(best['size']-base)/1e6:.1f}MB")

from collections import defaultdict
agg=defaultdict(lambda:[0,0])
for st in best["snap"].statistics("traceback"):
    frames=[f for f in st.traceback if "cleverly/" in f.filename and "site-packages" not in f.filename]
    key="?" if not frames else f"{frames[-1].filename.split('cleverly/')[-1]}:{frames[-1].lineno}"
    if frames and len(frames)>2: key += f" <- {frames[-3].filename.split('cleverly/')[-1]}:{frames[-3].lineno}"
    if frames and len(frames)>1: key += f" <- {frames[-2].filename.split('cleverly/')[-1]}:{frames[-2].lineno}"
    agg[key][0]+=st.size; agg[key][1]+=st.count
tot=sum(v[0] for v in agg.values())
print(f"total at sample {tot/1e6:.1f}MB = {tot/design_bytes:.1f} designs; n-vector={8*n/1e6:.2f}MB")
for k,v in sorted(agg.items(), key=lambda kv:-kv[1][0])[:25]:
    print(f"{v[0]/1e6:8.1f} MB ({v[0]/(8*n):6.0f} nvec) x{v[1]:<5} {k}")

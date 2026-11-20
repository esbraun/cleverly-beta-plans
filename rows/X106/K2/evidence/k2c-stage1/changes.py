"""K2c stage 1: each bitwise change alone and together, median of five alternating runs (threads 1).

Uses the patches of ../k2c-stage0/proto.py: 'take' (cached [1, z] with C-ordered take), 'sq'
(cached z**2 only), 'take_sq' (both). Binary default-grid path, n = 66,667, p = 4 and 20.
"""
import os, sys
for v in ("OMP", "OPENBLAS", "MKL"):
    os.environ[f"{v}_NUM_THREADS"] = "1"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "k2c-stage0"))
import json, statistics
import numpy as np
import proto
from proto import L

def set_sq_only():
    proto.setvariant("base")
    def init(self, *a, **kw):
        proto.ORIG_INIT(self, *a, **kw)
        self.z2 = self.z**2
        self.zf = self.z.T
    L._Problem.__init__ = init
    L._cd_class = proto.cd_sq

VARIANTS = {"base": lambda: proto.setvariant("base"), "take": lambda: proto.setvariant("take"),
            "sq": set_sq_only, "take_sq": lambda: proto.setvariant("take_sq")}
out = []
for p in (4, 20):
    x, t, wt = proto.data(66_667, p, 2)
    wt = np.ones_like(wt)
    times = {k: [] for k in VARIANTS}
    ref = None
    for r in range(5):
        for k in (list(VARIANTS) if r % 2 == 0 else list(reversed(VARIANTS))):
            VARIANTS[k]()
            s, fits = proto.run(x, t, wt, 2)
            times[k].append(s)
            if k == "base" and ref is None:
                ref = fits
            elif ref is not None and k != "base":
                assert all(a.coef.tobytes() == b.coef.tobytes() and a.intercept.tobytes() == b.intercept.tobytes()
                           for a, b in zip(ref, fits)), (p, k)
    med = {k: statistics.median(v) for k, v in times.items()}
    row = {"p": p, **{f"{k}_s": round(v, 3) for k, v in med.items()},
           **{f"r_{k}": round(med["base"] / med[k], 3) for k in VARIANTS if k != "base"}}
    print(json.dumps(row), flush=True)

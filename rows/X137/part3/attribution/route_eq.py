import sys, warnings, hashlib, pickle, os
sys.path.insert(0, "/home/user/cleverly-beta-plans/external-review/library-audit-2026-12-06")
sys.path.insert(0, "/tmp/x137/x165")
from harness import data as hdata
from harness.learners import learner_set
from harness.routes import Context
import x165_routes, numpy as np
warnings.simplefilter("ignore")
out = {}
for route, kw in [("blip", {"censoring": False}), ("blip", {"censoring": True}), ("snmm", {"censoring": False}), ("learned", {"nodes": 2}), ("learned", {"nodes": 3})]:
    for n, p in [(1500, 8), (2500, 30)]:
        frame, truth = hdata.make("longitudinal", n=n, p=p, **kw)
        ctx = Context(frame=frame, truth=truth, learners=learner_set("L0"), options={})
        w = getattr(x165_routes, route)(ctx)
        try:
            res = w.fit()
            df = w.report(res)
            h = hashlib.sha256(pd_bytes := df.to_csv(float_format="%a" if False else None).encode()).hexdigest()
            vals = df.select_dtypes("number").to_numpy()
            h = hashlib.sha256(vals.tobytes()).hexdigest()
        except Exception as e:
            h = f"ERR {type(e).__name__}: {str(e)[:120]}"
        key = f"{route} {kw} {n}x{p}"; out[key] = h; print(key, h[:16], flush=True)
pickle.dump(out, open(sys.argv[1], "wb"))

import sys
sys.argv = ["x", "none"]
import _lra_mar_sim as s
s.init()
for n in (1000, 4000, 16000):
    for setting in ("pislow",):
        out = s.one(setting, n, 1)
        print(setting, n, [(r["estimand"], round(r["term"], 5), round(r["se"], 5), round(r["term"] / r["se"], 3)) for r in out], flush=True)

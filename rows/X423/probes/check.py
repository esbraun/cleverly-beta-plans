"""Pass X415's test file (448c5bcc1) as argv[1]."""
import runpy, sys
import numpy as np
import pandas as pd

t = runpy.run_path(sys.argv[1])
if __import__("os").getenv("TRIAL"):
    import trial
def check(name, d, ch, match=False):
    k = len(d)
    d = d.copy()
    d["wt_"] = 1.05 + .3*(np.arange(k)%3)
    p = pd.concat([d, d.sample(60, random_state=1).assign(wt_=-0.)], ignore_index=True)
    if name == "direct_ate":
        t["build"].__globals__["DirectRiesz"] = lambda **kw: direct(**(kw if match else dict(kw, penalty=.75)))
    a, wa, x = t["fit"](name, ch, d)
    order = t["match"](k, len(p), x, t["fit"](name, ch, p)[2]) if x else np.arange(len(p))
    b, wb, y = t["fit"](name, ch, p.iloc[order].reset_index(drop=True))
    for u,v in zip(x,y,strict=True):
        np.testing.assert_array_equal(u,v[np.argsort(order)[:k]])
    e,f = (r.estimates["ate"] for r in (a,b))
    raw = t["values"](e)[0]
    if not (e.supplies_inference and f.supplies_inference):
        print(name,ch,match,e.psi,f.psi,t["metadata"](e),t["metadata"](f),wa,wb)
        return None
    delta = (t["values"](f)[0]-t["padded"](name,"ate",e,raw,k))/e.std_error
    print(name,ch,match,raw,t["values"](f)[0],t["metadata"](f),wa,wb,t["stored"](b),delta)
    return delta

direct = t["DirectRiesz"]
if __name__ == "__main__":
    check("drtmle",t["frame"]("drtmle","Z"),"Z")
    for fixed in (False,True):
        for matched in (False,True):
            check("direct_ate",t["frame"]("direct_ate","Z"),"Z" if fixed else "Zdefault",matched)

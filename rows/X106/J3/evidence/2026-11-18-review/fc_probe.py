import sys, os, json, hashlib, tracemalloc, numpy as np
from cleverly.longitudinal import drift
out_dir = sys.argv[1]; n = int(sys.argv[2]); K = int(sys.argv[3])
def view(seed, held_c0=False, held_t=False):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A = (rng.random(n) < 1/(1+np.exp(-W))).astype(float)
    at_risk = np.zeros((n,K),bool); ev = np.zeros((n,K)); el = np.zeros((n,K),bool); ce = np.zeros((n,K))
    alive = np.ones(n,bool)
    for t in range(K):
        el[:,t] = alive; c = alive & (rng.random(n) < 0.08); ce[:,t] = c; alive = alive & ~c
        at_risk[:,t] = alive; e = alive & (rng.random(n) < 1/(1+np.exp(2-0.5*W))); ev[:,t] = e; alive = alive & ~e
    g_a = np.clip(1/(1+np.exp(-W)) + rng.normal(0,.02,n), .05,.95)
    g_r = np.clip(0.08 + rng.normal(0,.01,(n,K)), .01, .3)
    h = np.clip(1/(1+np.exp(2-0.5*W))[:,None] + rng.normal(0,.02,(n,K)), .01,.9)
    hc = np.zeros(K,bool); hc[0] = held_c0
    return drift.PaperView(arm=A,g_a=g_a,g_r=g_r,h=h,at_risk=at_risk,events=ev,eligible=el,censored=ce,
        held_treatment=held_t,held_censoring=hc,held_hazard=np.zeros(K,bool))
res = {}
for name, kw in [("plain",{}),("skip0",{"held_c0":True}),("noA",{"held_t":True}),("skip0_noA",{"held_c0":True,"held_t":True})]:
    for tau in sorted({1,2,5,K}):
        v = view(7, **kw)
        st = drift._State(v.g_a.copy(), v.g_r.copy(), v.h.copy())
        red = drift._Reductions(v, st, tau, (0.01, 1.0))
        tracemalloc.start(); tracemalloc.reset_peak(); c0,_ = tracemalloc.get_traced_memory()
        co = drift.fit_coefficients(red, tau, 0.01)
        c1, pk = tracemalloc.get_traced_memory(); tracemalloc.stop()
        h = hashlib.sha256()
        for arr in (co.a, *co.r, *co.l, co.c): h.update(np.ascontiguousarray(arr).tobytes())
        h.update(repr(co.hits).encode()); h.update(repr(red.records).encode())
        res[f"{name}/tau{tau}"] = dict(digest=h.hexdigest(), peak_arrays=round((pk-c0)/(8*n),1), cache=len(red._cache), records=len(red.records))
print(json.dumps(dict(file=drift.__file__, res=res), indent=0))

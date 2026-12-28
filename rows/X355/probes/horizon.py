"""Long-horizon studies: share of draws with U*sqrt(n) >= .5 for each policy plan, at every registered size. No fits. horizon.py i k draws"""
import warnings; warnings.filterwarnings("ignore")
import sys, dataclasses, collections, proto2 as proto, numpy as np
from cleverly.longitudinal import sequential as S
from tests.studies import long_horizon_common as C, long_horizon_properties as P
from tests.studies import canonical_long_horizon_sdr as a, canonical_long_horizon_ltmle as b, canonical_long_horizon_categorical_ltmle as c
class Stop(BaseException): pass
_p=proto.patched; proto.MODE="iter"
def stop(*x): _p(*x); raise Stop
S.preflight_policy_support=stop
POL={"coin","mix","coinlast","mixlast","taper"}
i,k,N=map(int,sys.argv[1:]); J=[]
for m in (a,b,c):
    for s in m.SCENARIOS:
        if set(s.plans)&POL and s.n_folds==1: J.append((s.name,s.K,s.m,s.n,tuple(p for p in s.plans if p in POL),lambda r,m=m,s=s:m.draw_scenario(s.name,s.n,r)[0]))
def names(o):
    if isinstance(o,str): return {o}&POL
    if isinstance(o,(tuple,list)): return set().union(*map(names,o)) if o else set()
    if dataclasses.is_dataclass(o): return set().union(*(names(getattr(o,f.name)) for f in dataclasses.fields(o)))
    return set()
for tag in P.D.STUDIES:
    for f in P.fit_sets(tag):
        q=set().union(*(names(x) for x in f.arms))
        if q: J.append((tag+" "+f.name,f.K,f.m,f.n,tuple(sorted(q)),lambda r,tag=tag,f=f:P.draw((tag,f.name,r,1,f.n))))
J=J[i::k]
for nm,K,m,n,pl,dr in J:
    v=collections.defaultdict(list)
    for r in range(N):
        proto.LOG.clear()
        try: C.fit(dr(r),K,m,pl)
        except Stop: pass
        for l,u,nn in proto.LOG: v[l].append(u*nn**.5)
    print(nm,"K",K,"m",m,"n",n," ".join(f"{l}: {np.mean(np.array(x)>=.5):.2f} (max {max(x):.2f})" for l,x in v.items()),flush=True)
print("done",len(J))

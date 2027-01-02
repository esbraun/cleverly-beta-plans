import sys, math, warnings, numpy as np; warnings.simplefilter("ignore")
from dataclasses import replace
import cleverly.inference.influence as I
from tests.unit.test_level_bound import spaced,_gain
from cleverly.inference.results import linear_functional
mode=sys.argv[1]; orig=I.ParameterEstimate._carrying_curve; T=np.finfo(float).tiny
def patched(s):
    c = s._level_loss is not None and s.components is not None and 0<s._unit<1
    if mode in("one","both"): c=c and s.variance>=T
    if mode=="both": c=c and s._unit**2>=T
    if not c: return orig(s)
    k=s.influence_curve; object.__setattr__(s,"influence_curve",np.ldexp(np.asarray(k),-math.frexp(s._unit)[1]))
    try: return orig(s)
    finally: object.__setattr__(s,"influence_curve",k)
if mode!="base": I.ParameterEstimate._carrying_curve=patched
unit,at=spaced.__wrapped__()
n=["a","b"]
def s(p,d): return (tuple(float(x/d) for x in p.ci),p._added/d/d) if p.supplies_inference else p.inference
for d in (1e-150,7e-153,1e-153,1e-154,1e-160):
    r=at(d); rk=[x for x in r.estimates if x.startswith("risk")]; n=[rk[0],rk[2]]; k=[x for x in r.estimates if x.startswith("rmtl") and " vs " in x][0]
    print(d,"stored",s(r.estimates[k],d),"var",r.estimates[k].variance)
    for o in (n,n[::-1]): print("   fresh w=1",s(_gain(r.estimates,o,1.0),1),"w=d",s(_gain(r.estimates,o,d),d))
    a=[x for x in r.estimates if x.startswith("ate") and "t=1]" in x or x.startswith("ate") and f"t={d}]" in x]
    for a0 in a[:1]:
        h=dict(r.estimates); h[a0]=replace(h[a0],inference="constant_node_plugin",_level_loss=None)
        nn=[x for x in r.estimates if x.startswith("risk")][:1]+[x for x in r.estimates if x.startswith("risk")][2:3]
        print("   stored ate refused:",s(_gain(h,nn,1.0),1))

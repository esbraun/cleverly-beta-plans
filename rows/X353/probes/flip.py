import sys; sys.argv=['x']; from laws7 import *
def f(s):
    o={}
    for d in ("old","new"):
        P.DECIDE=d; r=fit(s,2000,.5,.15,.15,.003,.003,.5,.5); o[d]={k:(e.inference,e.support.label,e.plugin_std_error,None if e.unseen is None else e.unseen.shift) for k,e in r.estimates.items()}
    return [(s,k,o["old"][k],o["new"][k]) for k in o["old"] if o["old"][k][0]!=o["new"][k][0]]
for x in sum(Parallel(4)(delayed(f)(330000+i) for i in range(40)),[]): print(x)

"""C8/I8 of plan section 5: small-bound reference and bounded coverage of the inner W and outer W, fresh seeds."""
import sys,os; sys.path[:0]=["/tmp/rv"]
sys.argv=["x","-","Q",".30",".3","coin","8000","1","3389","1"]
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/blipr.py").read().split("\ndef one(s)")[0]
try: exec(src)
except ValueError: raise
import time,warnings,numpy as np,pandas as pd
T=qtruth()[1]
def one(s):
    warnings.simplefilter("ignore"); d=law(8000,np.random.default_rng([90211,s])); o=dict(s=s)
    for nm,b in (("ref","1e-6"),("b",".30")):
        f=fit(d,b); e=[v for k,v in f.items() if k.startswith("blip_projection[A2")][1]; i=list(f.node_fits[1].estimates.values())[3]
        for q,x in (("out",e),("in",i)): lo,hi=x.plugin_interval; o[q+nm]=lo<=T<=hi; o[q+nm+"psi"]=x.psi; o[q+nm+"se"]=x.plugin_std_error
    return o
if __name__=="__main__":
    t0=time.time(); R=[]; s=0
    with ProcessPoolExecutor(2) as ex:
        while time.time()-t0<240: R+=list(ex.map(one,range(s,s+20))); s+=20
    D=pd.DataFrame(R); print("n",len(D),"truth",T,{c:round(D[c].mean(),3) for c in ("outref","inref","outb","inb")},{q:round(D[q+"se"].mean()/D[q+"psi"].std(),3) for q in ("outref","inref")})

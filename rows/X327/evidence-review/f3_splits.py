"""Finding 3: check_model() with further splits, one of which withholds a tested contrast."""
from common import *
import sys
from cleverly.longitudinal import structural as module
def panel(seed, thin=4, n=1000, spread=1.0, wsd=0.0):
    r = np.random.default_rng(seed); w = r.normal(size=n); a1 = r.integers(0,2,n); a2 = r.integers(0,2,n)
    e = np.flatnonzero(a1==1); a2[e]=0; a2[r.choice(e,thin,replace=False)]=1; l2 = r.normal(size=n)
    y = (r.random(n) < .3+.2*a2).astype(float)
    d= pd.DataFrame(dict(W=w,A1=a1,L2=l2,A2=a2,Y=y))
    if wsd: d["wt"]=r.lognormal(0,wsd,n)
    return d
shown=mixed=0; done=[]
for thin,wsd in ((12,0),(25,1.0),(30,1.3)):
  shown=mixed=att=err=refits=0; ps=[]
  for seed in range(int(sys.argv[1])):
    d = panel(seed,thin,wsd=wsd); kw=dict(weights="wt") if wsd else {}
    try: r = fit(d, family="binomial", **kw)
    except Exception as ex:
        if seed==0: print(type(ex).__name__, str(ex)[:300])
        continue
    att+=1
    if not r[CONTRAST].supplies_inference: continue
    q=r.repeats[0].reference_design.decided({CONTRAST:1.}); near=min(q.events-.5,.1-q.silent,q.df-2)
    shown+=1; seen=[]
    real = r._refit
    def spy(folds, real=real):
        out = real(folds); seen.append(out.repeats[0].estimates[CONTRAST].inference); return out
    object.__setattr__(r, "_refit", spy)
    try:
        c = r.check_model(); pv=c.pvalue
    except Exception as ex: pv=type(ex).__name__+": "+str(ex)[:140]; err+=1
    refits+=len(seen)
    if "few_deciding_units_plugin" in seen:
        mixed+=1
        if len(ps)<8: ps.append((seed, seen.count("few_deciding_units_plugin"), pv))
  print(f"thin={thin} log weight SD {wsd}: fits {att} shown {shown} with a withheld further split {mixed}; refits {refits}, check refused {err}", ps)

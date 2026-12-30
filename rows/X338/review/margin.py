"""Smallest scored raw cumulative probability over the bound, per registered fit set (first ids). Rows under 1 mean the bound clips a scored row."""
import sys,json,warnings,time
warnings.simplefilter("ignore")
import numpy as np
src=open("/home/user/cleverly-beta-plans/rows/X338/probes/replay.py").read()
pre=src[:src.index("old=E._msm_estimates")]
cs=src[src.index("def cases(i):"):src.index("log=Path")]
class P: pass
exec(pre,globals())
old=E._msm_estimates; orig=B.fit_prefix_retention; acc={}
def spy(data,fits,**kw):
    for m in fits:
        for x in m.fits:
            for nd in x.scored_nodes:
                q=nd.trained_on; raw=x.cumulative_unbounded[:,nd.time-1][q]; b=x.cumulative[:,nd.time-1][q]
                if raw.size: acc["min"]=min(acc["min"],float(raw.min())); acc["clip"]+=int((raw!=b).sum())
    return old(data,fits,**kw)
def ret(*a,**k):
    o=orig(*a,**k); r=np.cumprod(o.factors,axis=1); acc["pre"]=min(acc["pre"],float(np.nanmin(r))); acc["clip"]+=int((r!=o.cumulative).sum()); return o
E._msm_estimates=spy; B.fit_prefix_retention=ret
exec(cs,globals())
only=sys.argv[1]
for i in range(int(sys.argv[2])):
    for name,f in cases(i):
        if not name.startswith(only): continue
        acc.update(min=9.,pre=9.,clip=0); t=time.process_time()
        try: f()
        except Exception as ex: print(name,i,"ERR",type(ex).__name__,str(ex)[:100],flush=True); continue
        print(name,i,"min cell",round(acc["min"],5),"min prefix",round(acc["pre"],4),"clipped rows",acc["clip"],"sec",round(time.process_time()-t,2),flush=True)

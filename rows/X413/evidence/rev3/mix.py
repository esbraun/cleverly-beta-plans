"""X338's Mix law (normal outcome, two small groups under the bound, constant outcome model): do poor_overlap or limits_bind mark the intervals that a small reach keeps?
python mix.py <draws> <seed>"""
import os,sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[v]="1"
sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np,pandas as pd,warnings
from multiprocessing import Pool
warnings.filterwarnings("ignore")
import msmlaw as M  # tests/studies/_msm_cumulative_bound_law.py of cleverly-tmle 55f68a92, saved under this name
from simple import half,unit,limit_bias
def one(z):
    seed,i=z; d=M.draw("Mix",np.random.default_rng([338,seed,i])); f=M.fit("Mix",d,.4,1,1,plans_only=True); n=len(d)
    F=next(v for v in f.fits.values() if v.regimen.label=="always"); e=next(v for k,v in f.estimates.items() if k.startswith("ey") and "always" in k)
    g=np.asarray(F.cumulative_unbounded)[:,0]; b=np.asarray(F.cumulative)[:,0]; q=np.clip(np.asarray(F.steps[0].initial),0,1); D=np.asarray(e.influence_curve); s=np.sqrt((D**2).sum()); a=d[M.mixture.law.roles("mix")["treatment"][0]].values
    lo,hi=e.plugin_ci if hasattr(e,"plugin_ci") else (e.psi-1.96*e.plugin_std_error,e.psi+1.96*e.plugin_std_error)
    return dict(cover=float(lo<=.024<=hi),shown=e.supplies_inference,ratio=e.bound_ratio,reach=e.omission_reach,half=half(1/b,g),unit=unit(1/b,g,np.ones(n),2*d.Y.std(),s),bias=limit_bias(np.ones(n),g,b,None,2*d.Y.std())*n/s,clipped=int(((g<b)&(a==1)).sum()))
if __name__=="__main__":
    n,seed=int(sys.argv[1]),int(sys.argv[2])
    with Pool(4) as p: o=pd.DataFrame(p.map(one,[(seed,i) for i in range(n)],chunksize=10))
    o.to_csv(f"mix-{seed}.csv.gz",index=False); o["overlap"]=(o.half<12)|(o.unit>1); o["limit"]=o.bias>.65; o["mark"]=o.overlap|o.limit
    small=o.shown&(o.ratio<.95)&(o.reach<.65); high=o.shown&(o.reach>=.65)
    for k,z in {"all":o.index>=0,"shown":o.shown,"small reach, 12 or fewer":small&(o.clipped<=12),"small reach, more":small&(o.clipped>12),"high reach shown":high}.items():
        t=o[z]; u=t[~t.mark]; print(f"{k:28s} n {len(t):5d} covers {t.cover.mean():.3f} overlap {t.overlap.mean():.3f} limit {t.limit.mean():.3f} silent {len(u)} covers {u.cover.mean():.3f} | bias quantiles {t.bias.quantile([.05,.5,.95]).round(2).tolist()}")

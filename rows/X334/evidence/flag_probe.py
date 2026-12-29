"""Package fits of registered laws on pilot draws of their own: what form A leaves of each contrast.

    python flag_probe.py run OUT.csv CELL N [START]      (from the root of a checkout of the build, one thread a process)
    python flag_probe.py read OUT.csv... [--F 1.3]

The draws use the root seed 3340016 and no study's stream. Each row is one contrast of one fit: the estimate, the truth,
the SE without the added part (the policy-weighted one where the fit reports it) and with it, and whether each interval
covers. The factor of a fit is SE with / SE without: what a user would see change. `read` never chooses F."""
import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,".")
from dataclasses import replace
from pathlib import Path
import numpy as np,pandas as pd
def cells():
    from tests.studies import canonical_hazard_time_varying_multinode as h,canonical_mtp_policy_variance as m,mtp_policy_variance_properties as mp
    out={}
    for fit in h.FITS:
        for n in(1000,2000,8000): out[f"hazard/{fit}/{n}"]=(lambda s,n=n:h.draw_from_seed("multinode",n,s),lambda d,fit=fit:h.fit(fit,d))
    for sets in(mp.OPTION_SETS,mp.CALIBRATION_SETS):
        for k,c in sets.items():
            n=mp.CALIBRATION_N if k in mp.CALIBRATION_SETS else 5000
            for v,tag in((m.OPTION,"option"),(m.DEFAULT,"wald")): out[f"mtp/{k}/{tag}"]=(lambda s,c=c,n=n:(c.sample(n,s),c.truth()),lambda d,c=c,v=v:c.fit(d,v))
    return out
def one(cell,rep):
    draw,fit=cells()[cell];s=int(np.random.SeedSequence([3340016,sum(map(ord,cell)),rep]).generate_state(1)[0]);d,truth=draw(s);res=fit(d);rows=[]
    for name,t in truth.items():
        e=res[name]
        if e.components is None or not e.supplies_inference: continue
        bare=replace(e);object.__setattr__(bare,"_added",0.0);a,b=bare.ci;lo,hi=e.ci
        rows.append(dict(cell=cell,rep=rep,name=name,estimate=e.psi,truth=t,se=bare.std_error,se_built=e.std_error,scale=e.interval_scale,nodes=0 if e.components[0]._record is None else len(e.components[0]._record.population.nodes),bare=int(a<=t<=b),built=int(lo<=t<=hi),low=int(t<a),high=int(t>b),length=b-a,length_built=hi-lo,label=e.support.label))
    return rows
def read(paths,F):
    d=pd.concat([pd.read_csv(p) for p in paths]);d["f"]=d.se_built/d.se;out=[]
    for (c,n),x in d.groupby(["cell","name"]):
        u=x[x.f<=F*(1+1e-9)];g=x[x.f>F*(1+1e-9)];err=u.estimate-u.truth;sd=x.estimate.std()
        out.append(dict(cell=c,name=n,fits=len(x),factor=x.f.mean(),flagged=len(g)/len(x),ratio_all=x.se.mean()/sd,ratio_kept=u.se.mean()/u.estimate.std(),ratio_rmse=u.se.mean()/np.sqrt((err**2).mean()),bias_kept=err.mean()/sd,ratio_built=x.se_built.mean()/sd,ratio_A=np.where(x.f<=F*(1+1e-9),x.se,x.se_built).mean()/sd,cover_all=x.bare.mean(),cover_kept=u.bare.mean(),low=u.low.mean(),high=u.high.mean(),cover_flag_bare=g.bare.mean(),cover_flag=g.built.mean()))
    pd.set_option("display.width",330);print(pd.DataFrame(out).round(3).to_string(index=False))
if __name__=="__main__":
    a=sys.argv
    if a[1]=="read":
        F=float(a[a.index("--F")+1]) if "--F" in a else 1.3;read([p for p in a[2:] if p.endswith(".csv")],F)
    else:
        out,cell,n=Path(a[2]),a[3],int(a[4]);start=int(a[5]) if len(a)>5 else 0
        for r in range(start,start+n): pd.DataFrame(one(cell,r)).to_csv(out,mode="a",header=not out.exists(),index=False)

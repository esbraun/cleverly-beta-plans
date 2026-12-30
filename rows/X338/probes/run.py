"""Single process. Run from workspace root. Every complete line is one draw."""
import sys, warnings, time, json
from pathlib import Path
from dataclasses import replace
import numpy as np
from cleverly.inference.influence import omitted_ratio, omission_reach, bound_hides
from cleverly.longitudinal._omission import omission_error
from cleverly.longitudinal.estimator import _admits_small
from cleverly.inference.sparse import influence_row
import reproduce
from reproduce import clip as c

ev = Path(__file__).resolve().parents[1]/"evidence"
warnings.simplefilter("ignore")

def report(e, D, O, err, truth, z=None, data=None, small=False):
    args = (data.cluster,data.weights if data.is_weighted else None) if data else (None,None)
    R = omitted_ratio(D,O,*args)
    H = omission_reach(err,D,*args)
    lo,hi = e.plugin_interval
    return dict(R=R,H=H,hold=bound_hides(R,H),T2=small and influence_row("x",D,cluster=args[0]).variance_rel_sd>.125,
                psi=e.psi,se=e.plugin_std_error,lo=lo,hi=hi,t=truth,ref=z.plugin_interval if z else None,
                status=e.inference,label=e.support.label)

def msm(f,b,t,z=None):
    d=f.data
    draw=f.repeats[0]
    m=draw.msm_fits[0]
    plans={p.label:p for p in draw.replay_recipe.plans}
    L=np.linalg.solve(m.projection.jacobian,np.asarray(m.model.weighted_design).reshape(-1,len(m.beta)).T).T.reshape(d.n,-1,len(m.beta))
    L[np.abs(L)<1e-9*np.abs(L).max((0,1))]=0
    out={}
    for j,(k,e) in enumerate(f.estimates.items()):
        name=k[12:-1]
        if name not in t: continue
        O=np.zeros(d.n)
        err=0.
        small=False
        for i,x in enumerate(m.fits):
            l=L[:,i,j]
            if not l.any(): continue
            if x.omitted_curve_scaled is not None:
                O+=np.multiply(l,x.omitted_curve_scaled,out=np.zeros_like(l),where=l!=0)
            err+=omission_error(replace(d,weights=d.weights*abs(l)),x,plans[x.regimen.label],draw.mechanism,f.config.g_bounds)
            if b=="auto" and _admits_small(x):
                small |= any(np.any(nd.trained_on & (l!=0) & (x.cumulative[:,nd.time-1]<.01)) for nd in x.scored_nodes)
        out[name]=report(e,m.influence_curves[:,j],O*f.scaler.range,err*f.scaler.range,t[name],z[k] if z else None,d,small)
    return out

def panel(size,s):
    c.law.CLUSTER_SIZE=size
    c.J=2000 if size==1 else 40
    a=dict(c.law.columns(c.d))
    fr=c.law.draw(c.d,c.J,"equal40",70000+s)
    if size==1: fr=fr.drop(columns=c.law.ID)
    else: a["id"]=c.law.ID
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        f=c.est(True).fit(fr,**a)
    tr=[next(iter(c.law.truths(c.d,r).values())) for r in c.regs]
    out=msm(f,".1",dict(zip(c.names[1:],np.subtract(tr[1:],tr[0]))))
    for k,v in out.items():
        v.update(warn=any("Positivity" in x.category.__name__ for x in w),clip=max(f._max_truncated(x)[0] for x in f.repeats[0].msm_fits[0].fits))
    if s%10==0:
        g=c.est(False).fit(fr,**a)
        for k,v in out.items():
            e=g[f"ate_regimen[{k} vs never]"]
            v.update(mean=e.inference,mR=e.bound_ratio,mH=e.omission_reach)
    return out

def save(tag,s,func):
    p=Path(__file__).with_name(tag+".jsonl")
    if tag not in done:
        done[tag]={json.loads(l)["s"] for l in p.open()} if p.exists() else set()
    if s in done[tag]: return
    start=time.process_time()
    data=func(s)
    sec=time.process_time()-start
    with p.open("a",newline="\n") as h:
        print(json.dumps(dict(s=s,sec=sec,data=data),default=float),file=h)
    if s%25==0: print(tag,s,round(sec,3),data if s==0 else "",flush=True)
done={}
if __name__=="__main__":
    for s in range(1000):
        save("iid",s,lambda s:panel(1,s))
        if s<500: save("cluster",s,lambda s:panel(40,s))

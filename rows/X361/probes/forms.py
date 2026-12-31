"""In-memory transfer to the two-arm, in-sample, unweighted default fit only.
python forms.py known|estimated start count binary|continuous
Run each mode in a fresh interpreter. No changes to library files.
"""
from screen import fit, truth, M, np, reduced, expit, LinearRegression, warnings, time, sys, Path, csv
from scipy.special import logit
from scipy.optimize import brentq
from cleverly.utils.bounds import OutcomeScaler
import cleverly.targets.base as base
import cleverly.estimators.targeting as T
import importlib
tm=importlib.import_module("cleverly.estimators.tmle")
import inspect
original=base.counterfactual_means

def install():
    # Use X359's exact span, bounded tilt, order, final solve and record,
    # with unit basis for the natural sizes, retaining the mean group's two (8) columns.
    src=inspect.getsource(T.solve_projection_once)
    src=src.replace("assert nuisance.effect_modification is not None","assert group == 'mean'").replace(
        "terms = nuisance.effect_modification.design","terms = np.ones((data.n,1))")
    ns=vars(T).copy()
    exec("from __future__ import annotations\n"+src,ns)
    def once(data,nuisance,group,spec,**kw):
        return ns["solve_projection_once"](data,nuisance,group,spec,**{
            k:kw[k] for k in ("bounds","nuisance_bound","stop","reduction")})
    tm.solve_with_reduction=once
    old=tm.reduced_correction_parts
    def parts(y,q,a,r,p,**kw):
        d=old(y,q,a,r,p,**kw)
        g=np.clip(p,*kw["bounds"])
        for j,arm in enumerate(r.arms):
            v=g if j else 1-g
            d.d_g[arm]=r.qr[:,j]/kw["mechanism_index"][:,j]*((a==arm)-v)
        return d
    tm.reduced_correction_parts=parts

def nearest(x,z):
    z=np.unique(z)
    j=np.searchsorted(z,x)
    l=z[np.maximum(0,j-1)]
    h=z[np.minimum(len(z)-1,j)]
    return np.where(x-l<=h-x,l,h)

def hook(f,k,form,scale):
    v,u=f.V.to_numpy(),f.W.to_numpy()
    def means(y,targeted,sub,w,obs,corr):
        if form=="plain": return original(y,targeted,sub,w,obs,corr)
        assert corr is None and np.all(w==1)
        out={}
        for a in (0,1):
            g=f["p"+str(a)].to_numpy()
            b=f.A.to_numpy()==a
            q=targeted.arms[a]
            if form=="oracle":
                m=(expit(.5*v+.5*u+.75*v*u+a*(.5+.5*v+.25*u)) if scale.range==1
                   else v+u+1.5*v*u+a*(1+v+.5*u))
                r=scale.scale(m)-q
            else:
                x=nearest(g,g[b]) if form=="near" else g
                r=reduced(k)["reduced_outcome_learner"].fit(g[b,None],(y-q)[b]).predict(x[:,None])
            c=(b/g-1)*r
            if form=="shift":
                h=logit(q)
                fun=lambda d: np.mean(b/g*(y-expit(h+d/g))-c)
                if fun(-100)*fun(100)>0: raise ArithmeticError("shift infeasible")
                q=expit(h+brentq(fun,-100,100)/g)
                p=q.mean()
            else:
                p=(q-c).mean()
            out[float(a)]=base.ArmMean(p,b/g*(y-q)+q-p-c)
        return out
    return means

def run(mode,start,m,out):
    warnings.simplefilter("ignore")
    if mode=="estimated": install()
    t=truth("two") if out=="binary" else np.array([0.,1.])
    ks=("tree","cubic","s100")
    pairs=([(k,"one") for k in (*ks,"r100")] if mode=="estimated" else
           [("cubic","plain"),("cubic","oracle")]+[(k,h) for k in ks for h in ("near","shift")])
    p=Path(f"{mode}-{out}-{start}.csv")
    done=len(p.read_text().splitlines())-1 if p.exists() else 0
    with p.open("a",newline="") as h:
        writer=csv.writer(h,lineterminator="\n")
        if not h.tell(): writer.writerow("seed k form cpu fail p0 p1 diff se0 se1 sed hit0 hit1 hitd width".split())
        for i in range(done,int(m)*len(pairs)):
            s=int(start)+i//len(pairs)
            k,form=pairs[i%len(pairs)]
            f,_=M.draw("two",out,1000,np.random.default_rng([s,1000]))
            kw={} if out=="binary" else dict(outcome_learner=LinearRegression())
            if mode=="known":
                scale=OutcomeScaler.identity() if out=="binary" else OutcomeScaler.from_outcome(f.Y)
                base.counterfactual_means=hook(f,k,form,scale)
                kw["guard"]=()
            c=time.process_time()
            try:
                r=fit(f,k,mode=="known",**kw)
                e=[r.estimates[j] for j in ("ey0","ey1","ate")]
                hit=[int(x.ci[0]<=v<=x.ci[1]) for x,v in zip(e,[*t,t[1]-t[0]])]
                data=[0,*[x.psi for x in e],*[x.plugin_std_error for x in e],*hit,np.ptp(e[-1].ci)]
            except ArithmeticError as ex:
                if str(ex)!="shift infeasible": raise
                data=[1]
            writer.writerow([s,k,form,time.process_time()-c,*data])
            h.flush()
            if i<len(pairs): print(s,k,form,data,flush=True)
if __name__=="__main__": run(*sys.argv[1:])

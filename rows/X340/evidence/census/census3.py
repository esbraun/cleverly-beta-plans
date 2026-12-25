"""census.py SLUG REPS OUT [BUDGET_S]: replay the first REPS keys of every cell of a study's loops, in process,
and record each plan estimate's clipped share, today's status and the ratio R (NaN on a hazard fit)."""
import os,sys,time,json,warnings,importlib,traceback
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
os.environ["CLEVERLY_NUM_THREADS"]="1"
import numpy as np,pandas as pd
warnings.simplefilter("ignore")
slug,reps,out=sys.argv[1],int(sys.argv[2]),sys.argv[3]; budget=float(sys.argv[4]) if len(sys.argv)>4 else 1e9
meta={m["slug"]:m for m in json.load(open("/tmp/studies.json"))}[slug]
import cleverly.longitudinal.estimator as E
from cleverly.inference.influence import influence_variance
from tests.studies.evidence import replication as RP
KEY=["","", -1]; REC=[]; INFO=dict(slug=slug,loops=[],calls=0,off=0,errors=[],trunc=[]); T0=time.time()
STATUS=E.TRUNCATED_CUMULATIVE_STATUS

# ---- hazard routes: the omitted curve from the terms at inverse * (bounded / raw - 1)
from dataclasses import replace as _rep
import cleverly.longitudinal.hazard as HZ, cleverly.longitudinal.hazard_backward as HB, cleverly.longitudinal.separable as SP
CUR=[None]; ST=[]
def lift(raw,b):
    f=np.zeros(b.shape); z=raw<=0
    np.divide(b,raw,out=f,where=~z); f=np.where(z,0.,np.where(b!=raw,f-1,0.)); return f,z&(b!=raw)
def two(termsf,inputs,f,z):
    t=np.array(termsf(_rep(inputs,inverse=inputs.inverse*f[:,:,None])))
    if z.any():
        u=np.abs(np.array(termsf(_rep(inputs,inverse=inputs.inverse*z[:,:,None]))))>1e-12
        t=np.where(u,np.inf,t)
    return t
_inf=HZ.influence
def influence(state,inputs,horizons):
    if CUR[0] is not None and inputs.weight is None:
        f,z=CUR[0]; ST.append((two(lambda i:HZ._score_terms(state,i,horizons)[0],inputs,f,z)*inputs.weights) if (f.any() or z.any()) else None)
    return _inf(state,inputs,horizons)
def wrapT(fn,pos):
    def g(*a,**k):
        CUR[0]=lift(*[np.asarray(x,float) for x in a[pos]]); ST.clear()
        try: return fn(*a,**k)
        finally: CUR[0]=None
    return g
_cf=HZ._cell_fits
def cell_fits(data,plans,inputs,reports,horizons,oc,**k):
    out=_cf(data,plans,inputs,reports,horizons,oc,**k); causes=data.cause_labels or (None,)
    if os.environ.get("DBG"): print("ST",len(ST),[None if a is None else a.shape for a in ST],horizons)
    if inputs.weight is None and ST and ST[0] is not None:
        for r,p in enumerate(plans):
            for j,c in enumerate(causes):
                for h,t in enumerate(horizons):
                    A=ST[-1] if len(horizons)==1 or reports[horizons[0]][0] is reports[horizons[-1]][0] else ST[len(ST)-len(horizons)+h]; object.__setattr__(out[(p.label,c,t)],"_x340",np.asarray(A[r,j,h],float))
    return out
HZ.influence=influence; HZ._cell_fits=cell_fits
_o={}
for nm in ("target_regimens","target_mtp"):
    _o[getattr(HZ,nm)]=wrapT(getattr(HZ,nm),4)
_rf=HB._regimen_fits
def regimen_fits(data,plan,mech,fit,weight,horizons,causes,g_bounds,t_max):
    out=_rf(data,plan,mech,fit,weight,horizons,causes,g_bounds,t_max); raw,b=mech.cumulative_with_unbounded(data,plan,g_bounds); f,z=lift(np.asarray(raw,float),np.asarray(b,float))
    if f.any() or z.any():
        C=np.zeros((len(causes),len(horizons),data.n))
        for p,s in zip(fit.panels,fit.states):
            sh=p.inputs.at_risk.shape; k=p.node-1; ff=np.repeat(f[p.rows,k][:,None],sh[1],1); zz=np.repeat(z[p.rows,k][:,None],sh[1],1)
            T=two(lambda i:HB.node_curve_terms(s,i,p.horizons),p.inputs,ff,zz)
            for q,t in enumerate(p.reported): C[:,list(horizons).index(t),p.rows]+=T[:,q]
        C=C*np.asarray(data.weights,float)
        for j,c in enumerate(causes):
            for h,t in enumerate(horizons): object.__setattr__(out[(plan.label,c,t)],"_x340",C[j,h])
    return out
HB._regimen_fits=regimen_fits
SPN=[n for n in dir(SP) if n.startswith("target_sep") or n=="target_separable"]
_si=SP.influence
def sinf(state,inputs,targets):
    r=_si(state,inputs,targets)
    if CUR[0] is not None:
        f,z=CUR[0]
        if f.any() or z.any():
            z0=np.zeros_like(state.beta_d) if False else None
            base=_si(state,_rep(inputs,inverse=inputs.inverse*0.),targets)[1]
            o=np.array(_si(state,_rep(inputs,inverse=inputs.inverse*f[:,:,None]),targets)[1])-base
            if z.any():
                u=np.abs(np.array(_si(state,_rep(inputs,inverse=1.*np.broadcast_to(z[:,:,None],inputs.inverse.shape)),targets)[1])-base)>1e-12; o=np.where(u,np.inf,o)
            ST.append((targets,o))
    return r
SP.influence=sinf
def wrapS(fn):
    def g(*a,**k):
        oc=next(x for x in a if isinstance(x,tuple) and len(x)==2 and hasattr(x[0],"shape")); CUR[0]=lift(*[np.asarray(x,float) for x in oc]); ST.clear()
        try: out=fn(*a,**k)
        finally: CUR[0]=None
        for T,o in ST:
            for m,t in enumerate(T): object.__setattr__(out[(t.label,t.cause,t.horizon)],"_x340",np.asarray(o[m],float))
        ST.clear(); return out
    return g
for n in SPN: _o[getattr(SP,n)]=wrapS(getattr(SP,n))
INFO["sepfun"]=SPN
def rebind():
    for m in list(sys.modules.values()):
        for k,v in list(getattr(m,"__dict__",{}).items()):
            try:
                if v in _o: setattr(m,k,_o[v])
            except TypeError: pass
rebind()
def omitted(fit):
    """(curve or None if nothing clips or 'hazard', max clipped share, admits)"""
    share=0.
    for nd in fit.scored_nodes:
        r=E._clipped_prefix(fit.cumulative_unbounded,fit.cumulative,nd.time,nd.trained_on)
        if r.size: share=max(share,float(np.mean(r)))
    if share==0: return None,0.
    H=getattr(fit,"_x340",None)
    if fit.hazard_clever is not None: return ("hazard" if H is None else H),share
    n=len(fit.influence_curve_scaled); w=np.asarray(fit.obs_weights,float); o=np.zeros(n)
    for s in fit.steps:
        t=s.time-1; g=fit.cumulative_unbounded[:,t]; b=fit.cumulative[:,t]; q=np.asarray(s.trained_on)&(b!=g)
        e=np.asarray(s.pseudo_outcome-s.targeted,float); c=np.asarray(s.clever,float)
        with np.errstate(all="ignore"):
            x=c*(b/g-1)*e
        x=np.where(q&(c*e!=0),x,0.); o+=x
    return w*o,share
def ratio(c,o,cl):
    if o is None: return 1.
    if not np.all(np.isfinite(o)): return 0.
    n=len(c); a=influence_variance(c,cl); b=influence_variance(c+o,cl)
    return float(np.sqrt(a/(b+o.mean()**2))) if b+o.mean()**2>0 else 1.
orig=E._estimates
def patched(data,fits,scaler,reference,**kw):
    r=orig(data,fits,scaler,reference,**kw); INFO["calls"]+=1
    mode=kw.get("truncation","off")
    if mode=="off": INFO["off"]+=1
    om={id(f):omitted(f) for f in fits.values()}
    lev={}
    for name,e in r.estimates.items():
        fs=r.contributors[name]; sh=max(om[id(f)][1] for f in fs); hz=any(isinstance(om[id(f)][0],str) for f in fs)
        c=np.asarray(e.influence_curve,float); s=float(scaler.range)
        if hz: R=np.nan
        else:
            os_=[om[id(f)][0] for f in fs]
            if all(x is None for x in os_): o=None
            else:
                z=np.zeros(len(c)); o=(z if os_[0] is None else os_[0])-(0 if len(fs)<2 or os_[1] is None else os_[1]); o=s*o
            R=ratio(c,o,data.cluster)
        t2=False
        if mode=="auto":
            flags=[E._cumulative_truncation(f) for f in fs]
            if any(a for _,a in flags): t2=bool(E.influence_row(name,c,cluster=data.cluster).variance_rel_sd>E.SPARSE_INFLUENCE_THRESHOLD)
        own=bool(R<.95 or t2) if R==R else None
        new=own
        if len(fs)==2:
            L=[lev.get(id(f)) for f in fs]; new=True if True in [own,*L] else (None if None in [own,*L] else False)
        else: lev[id(fs[0])]=own
        REC.append((KEY[0],KEY[1],KEY[2],name,mode,sh,R,t2,str(e.inference),new,"H" if fs[0].hazard_clever is not None else "I",data.n))
    return r
E._estimates=patched
def fit_replicates(keys,fit_one,*,label,cell_of,replicate_of,draw=None,scenarios_of=None,collector=None,on_failure=None,**kw):
    groups={}; TL=time.time()
    for i,k in enumerate(keys):
        g=(str(cell_of(k)),str(scenarios_of(k)) if scenarios_of else "")
        L=groups.setdefault(g,[])
        if len(L)<reps: L.append((i,k))
    fitted=[];kept=[]; done={}
    # round-robin, so a budget cuts replicates and not cells
    for j in range(reps):
        for g,L in groups.items():
            if j>=len(L): continue
            if time.time()-TL>budget: INFO["trunc"].append([label,j,len(groups)]); break
            i,k=L[j]; KEY[:]=[label,(g[0]+"|"+g[1])[:300],int(replicate_of(k))]
            try:
                v=fit_one(k,None if draw is None else draw(k))
                kept.append((i,k,v))
            except Exception as x: INFO["errors"].append([label,g[0][:80],repr(x)[:200]])
        else: continue
        break
    kept.sort(key=lambda z:z[0]); INFO["loops"].append([label,len(groups),len(kept),round(time.time()-T0,1)]); dump()
    if collector is not None:
        for p,(i,k,v) in enumerate(kept): collector.add(i,v)
    return RP.Outcomes(keys=[k for _,k,_ in kept],fitted=[v for *_,v in kept],failed=[],failures=pd.DataFrame(columns=list(RP.FAILURE_FIELDS)),reused=0,substituted=False)
def dump():
    pd.DataFrame(REC,columns="label cell rep name mode share R t2 status new eng n".split()).to_parquet(f"{out}/{slug}.parquet")
    INFO["sec"]=round(time.time()-T0,1); json.dump(INFO,open(f"{out}/{slug}.json","w"))
old=RP.fit_replicates; RP.fit_replicates=fit_replicates
run=importlib.import_module(meta["run"]); prop=importlib.import_module(meta["prop"])
for m in list(sys.modules.values()):
    if getattr(m,"fit_replicates",None) is old: m.fit_replicates=fit_replicates
    if getattr(m,"_estimates",None) is orig: m._estimates=patched
rec=run.STUDY
rebind()
def go(f,what):
    try: f()
    except BaseException as x: INFO["errors"].append(["after:"+what,"",(repr(x)+" @ "+traceback.format_exc().strip().splitlines()[-3].strip())[:400]])
    dump()
KEY[0]="noseam"
go(lambda:run.draw_and_fit(replicates=rec.replicates,n=rec.n,n_jobs=1),"primary")
KEY[:]=["noseam","",-1]
go(lambda:(prop.generate_property_artifacts if hasattr(prop,"generate_property_artifacts") else prop.generate_property_rows)(n_jobs=1),"properties")
INFO["done"]=True; dump()

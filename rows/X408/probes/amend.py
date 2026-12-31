"""Development only. From workspace root with probes and evidence on import path."""
import inspect, runpy, sys
import span
exec("import numpy as np\n"+inspect.getsource(span.decide).replace("width=max(width,hi-lo)","width+=hi-lo"),span.__dict__)
from routes import *
from cleverly._model_scope import _loadings
from cleverly.longitudinal.regimen import Regimen
from cleverly.longitudinal.sequential import boundary_cells
from dataclasses import replace
original=proto.attach
stats=[]
def attach(data,out,ms=()):
    if len(data.cause_labels)<2: return out
    H=max(f.horizon for fs in out.contributors.values() for f in fs)
    paid={}
    seen={}
    for name,fs in out.contributors.items():
        for f in fs:
            if f.horizon!=H or f.simulation is not None or f.at_risk_levels is not None: continue
            lab=f.regimen.label
            if lab not in seen: seen[lab]=(np.zeros((len(data.cause_labels),H),bool),np.zeros(len(data.weights),bool))
            z,last=seen[lab]
            for node in f.scored_nodes:
                t=node.time
                r=node.trained_on&(node.clever!=0)&(data.weights>0)&data.uncensored_through(t)
                if t>1: r&=data.event_by(t-1)==0
                for j,c in enumerate(data.cause_labels): z[j,t-1]|=np.any(data.event_by(t,c)[r])
                if t==H: last|=r
            if len(fs)!=1 or ms: continue
            e=out.estimates[name]
            got=np.zeros_like(last)
            mass=[]
            if f.hazard_clever is not None:
                for cell in boundary_cells(f):
                    if cell.time==H and cell.mass is not None and data.event_by(H)[cell.rows].all():
                        mass.append(cell.mass.sum()/len(last))
                        if e.node is not None and np.any(e.node.loadings.loadings[:,e.node.gradient==1,e.node.loadings.times.index(H)]>0): got|=cell.rows
            if z[data.cause_labels.index(f.cause)].any(): paid[lab]=paid.get(lab,True) and isinstance(f.regimen,Regimen) and got[last].all()
            if lab=="rule": stats.append((last.sum(),got[last].sum(),mass))
    masks={lab:(bool(r.any() and data.event_by(H)[r].all()),z) for lab,(z,r) in seen.items()}
    if not any(t[0] for t in masks.values()): return out
    rec={}
    if ms:
        for m in ms:
            D=m.model.design
            w=data.weights
            scale=np.maximum(abs(D[w>0]).max((0,1)),np.finfo(float).tiny)
            Ld=_loadings(D,m.model.weights,w)/scale
            raw=np.stack([f.steps[0].value for f in m.fits],1)
            exact=np.einsum('icp,ic->p',Ld,raw)
            b=Ld.sum(0)
            pooled=np.array([f.psi_scaled for f in m.fits])@b
            assert np.allclose(exact,m.beta,atol=1e-10,rtol=0)
            stats.append((len(m.beta),abs(m.beta-exact).max(),abs(m.beta-pooled).max(),abs(m.beta-pooled*scale).max()))
            for k,term in enumerate(m.model.terms):
                rec[f"msm_regimen[{term}, {m.cause}]"]=tuple((f.regimen.label,masks[f.regimen.label],data.cause_labels.index(f.cause),f.horizon,v) for f,u in zip(m.fits,Ld[:,:,k].T) for v in (u[u>0].sum(),u[u<0].sum()) if v!=0)
    else:
        for name,fs in out.contributors.items():
            rec[name]=tuple((f.regimen.label,masks[f.regimen.label],data.cause_labels.index(f.cause),f.horizon,v) for f,v in zip(fs,(1.,-1.)) if f.regimen.label in masks and not (paid.get(f.regimen.label) and masks[f.regimen.label][0]))
    return replace(out,estimates={k:replace(e,closure=rec[k]) for k,e in out.estimates.items()})
proto.attach=attach

def design(case):
    def X(p,h,x):
        a=np.ones(len(x))
        b=a*7*(p=="rule")
        v=np.asarray(x["W"])
        return np.column_stack(dict(base=[a,b],vary=[a,b+v],extra=[a,b,v],duplicate=[a,b,2*b],zero=[a,b,0*a],time=[a,b,a*(h==2)])[case])
    return MSM(design=X,terms=("base","effect") if case in ("base","vary") else ("base","effect","third"),
               design_kind="known",weights=lambda p,h,x:np.full(len(x),1.+(p=="rule")),weights_kind="known")

def check_m():
    for case,kw in [('base',{}),('vary',{}),('extra',{}),('duplicate',{}),('zero',{}),('time',{}),('base',dict(weights="wt")),('base',dict(id="cl")),('base',dict(n_folds=5)),('base',dict(n_folds=3,repeats=2)),('extra',dict(weights="wt",id="cl",n_folds=3,repeats=2))]:
        stats.clear()
        print(case,kw,end=" ")
        try:
            fitr=seeded(d.assign(wt=np.linspace(.2,3,len(d)),cl=dw.cl),msm=design(case),horizons=[1,2] if case=="time" else [2],reference=None,**kw)
            b=np.array([7. if 'effect' in k else float('base' in k) for k in fitr.estimates])
            e=fitr.contrast(lambda x:float(x@b),list(fitr.estimates),gradient=lambda x:b)
            print(len(stats),np.max(stats,0),e.psi,e.inference,flush=True)
        except Exception as err: print(type(err).__name__,str(err)[:170],flush=True)

def jk(mode):
    z=ds.assign(wt=1.)
    for j in range(10): z["jk"+str(j)]=np.where(np.arange(len(d))%10==j,0.,10/9)
    des=cleverly.ReplicateDesign(columns=tuple("jk"+str(j) for j in range(10)),type="JK1")
    data=L.LongitudinalData.from_frame(z,replicates=des,weights="wt",treatment="A",baseline=["W"],outcome=o)
    return LTMLE(one,reference="ctl",horizons=[1,2],n_folds=1,random_state=408004,survival_model="hazard",outcome_learner=LogisticRegression(random_state=408016),treatment_learner=LogisticRegression(random_state=408003),competing_learner=LogisticRegression(random_state=408015),replicate_variance=mode).fit(data)

def check_h():
    z=ds.copy()
    j=z.index[(z.W==1)&(z.A==1)&(z.E1==0)][0]
    z.loc[j,["P2","Q2","E2"]]=0
    tri=law(408031,p=(.3,.4,1.),q=(.1,.2,.2))
    tri.A=(tri.A==tri.W).astype(int)
    multi=d.copy()
    multi.loc[(multi.A==1)&(multi.W==0)&(multi.E2==0),["E2","P2"]]=1
    tiny=ds.assign(wt=np.where((ds.A==1)&(ds.E1==0),1e-9,1.))
    for tag,df,kw in [('base',ds,{}),('folds',ds,dict(n_folds=5)),('repeat',ds,dict(n_folds=3,repeats=2)),('survivor',z,{}),('zero',z.assign(wt=np.where(z.index==j,0.,1.)),dict(weights='wt')),('heavy',ds.assign(wt=np.where(ds.index%37==0,99.,1.)),dict(weights='wt')),('tiny',tiny,dict(weights='wt')),('three',tri,{}),('cluster',ds.assign(cl=dw.cl),dict(id='cl')),('dynamic',d,dict(regimens=REG)),('partial',multi,dict(regimens=REG)),('iterated',ds,{}),('linearized',ds,{}),('refit',ds,{}),('jack',ds.assign(cl=ds.index%10),dict(id='cl',cluster_variance='jackknife',outcome_learner=LogisticRegression(random_state=408016),competing_learner=LogisticRegression(random_state=408015)))]:
        stats.clear()
        print(tag,end=" ")
        try:
            r=jk(tag) if tag in ('linearized','refit') else seeded(df,'iterated_mean' if tag=='iterated' else 'hazard',**(dict(regimens=one)|kw))
            e=total(r,k=3 if tag=='three' else 2)
            print(stats[:2],e.inference,e.plugin_std_error,None if e.node is None else e.node.node_variance,flush=True)
        except Exception as err: print(type(err).__name__,str(err)[:650],flush=True)
if __name__=="__main__":
    for group in sys.argv[1:]:
        if group=="m": check_m()
        elif group=="h": check_h()
        else:
            sys.argv=[group]
            runpy.run_module(group,run_name="__main__")

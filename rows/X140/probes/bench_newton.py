import sys; sys.argv=[sys.argv[0],sys.argv[1],"40","20","10","0","1",sys.argv[2]]
src=open('proto_surv.py').read().split("C._HazardSelector.position=both")[0]; exec(src)
from cleverly.learners.glm import _active_columns_blocked,_gram_schmidt_keep
nt=int(sys.argv[7])
def newton(design,active,target,wts,coef0):
    "the loop of _newton_passes from coef0; mu of the accepted eta reused"
    coef=coef0.copy(); W=int(active.sum()); passes=0; ok=False
    dev=C._deviance_blocks(lambda:design.blocks(active),coef,target,wts)
    for _ in range(100):
        score=np.zeros(W); info=np.zeros((W,W)); passes+=1
        for at,x in design.blocks(active):
            mu=expit(x@coef); w_=wts[at]; score+=x.T@(w_*(target[at]-mu)); info+=(x*(w_*mu*(1-mu))[:,None]).T@x
        mv=np.linalg.solve(info,score); coef=coef+mv
        if np.max(np.abs(mv))<=1e-10*(1+np.max(np.abs(coef))): ok=True; break
    return coef,passes,ok
def rs(selector,horizons):
    m=selector.mechanisms; cov=m.covariates; acc=(C.TREATMENT_TERM,)+cov[:nt]; new=acc+(cov[nt],)
    _,rows,_=m._splits("full",None)[0]; fitted,_,_=m.node_status(1,rows); mem=[np.flatnonzero(m.eligible[:,k]&rows) for k in fitted]
    D=lambda terms:C._StackedDesign(data.baseline,m.observed,mem,tuple(fitted),[None if t==C.TREATMENT_TERM else cov.index(t) for t in terms],m.block_rows)
    tg=np.concatenate([m.censored[r,k] for r,k in zip(mem,fitted)]).astype(float); wt=np.concatenate([data.weights[r] for r in mem])
    o={"rows":int(tg.size),"k":len(fitted)+nt+2}
    d=D(new); t=time.perf_counter(); base=C._logistic_blocked(d,tg,wt); o["shipped"]=time.perf_counter()-t
    t=time.perf_counter(); act=C._active_columns_blocked(((x,wt[a]) for a,x in d.blocks(None)),d.n_columns); o["alias"]=time.perf_counter()-t
    allt=(C.TREATMENT_TERM,)+cov; da=D(allt); t=time.perf_counter()
    G=np.zeros((0,da.n_columns))
    for a,x in da.blocks(None): G=np.linalg.qr(np.vstack([G,x*np.sqrt(wt[a])[:,None]]),mode="r")
    o["alias_once_all"]=time.perf_counter()-t
    keep=list(range(len(fitted)))+[len(fitted)+allt.index(q) for q in new]
    t=time.perf_counter(); a2=_gram_schmidt_keep(G[:,keep]); o["alias_from_R"]=time.perf_counter()-t; o["same_active"]=bool((a2==act).all())
    par=C._logistic_blocked(D(acc),tg,wt)
    c0=np.r_[par.coef,0.0]
    t=time.perf_counter(); c1,p1,k=newton(d,act,tg,wt,np.zeros(c0.size)); o["cold"]=time.perf_counter()-t; o["cold_passes"]=p1
    t=time.perf_counter(); c2,p2,k=newton(d,act,tg,wt,c0); o["warm"]=time.perf_counter()-t; o["warm_passes"]=p2; o["maxdiff"]=float(np.max(np.abs(c2-base.coef)))
    print(json.dumps({k:(float(f"{v:.3g}") if isinstance(v,float) else v) for k,v in o.items()}),flush=True); raise SystemExit
C.run_selection=rs; fit()

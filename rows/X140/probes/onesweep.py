"""Bit-identical one-sweep Newton (B3 of rev 3) against the shipped fit; argv n k2"""
import sys; n,nt=int(sys.argv[1]),int(sys.argv[2]); sys.argv=['x']
from rule_common import *
from cleverly.learners.glm import _gram_schmidt_keep,_active_columns_blocked
def sweep(blocks,coef,target,weights,W):
    dev=0.; score=np.zeros(W); info=np.zeros((W,W)); big=False
    for at,x in blocks():
        eta=x@coef; w=weights[at]; t=target[at]
        with np.errstate(all="ignore"):
            dev+=np.sum(w*(np.logaddexp(0.,eta)-t*eta)); mu=expit(eta); score+=x.T@(w*(t-mu)); info+=(x*(w*mu*(1.-mu))[:,None]).T@x
        big|=bool(np.any(np.abs(eta[w>0])>C._SEPARATION_ETA))
    v=float(2.*dev); return (v if np.isfinite(v) else np.inf),score,info,big
def newton1(blocks,active,target,weights):
    W=int(active.sum()); coef=np.zeros(W); conv=False; dev,score,info,big=sweep(blocks,coef,target,weights,W); passes=1
    for _ in range(C._GLM_MAX_ITER):
        try: move=np.linalg.solve(info,score)
        except np.linalg.LinAlgError: move=np.linalg.lstsq(info,score,rcond=None)[0]
        if not np.all(np.isfinite(move)): break
        for _ in range(C._GLM_HALVINGS):
            tr=sweep(blocks,coef+move,target,weights,W); passes+=1
            if np.isfinite(tr[0]): break
            move=move/2.
        else: break
        coef=coef+move; dev,score,info,big=tr
        if np.max(np.abs(move))<=C._GLM_TOL*(1.+np.max(np.abs(coef))): conv=True; break
    if not np.isfinite(dev) or big: conv=False
    return coef,conv,passes
if __name__=="__main__":
    rng=np.random.default_rng(0); bad=0
    for i in range(400):   # dense fits, many separated or near-singular
        m=60; k=4; X=np.column_stack([np.ones(m),rng.standard_t(1.5,size=(m,k))]); 
        if i%4==0: X[:,-1]=np.float32(1.8*X[:,1]+32)
        y=(rng.random(m)<expit(X@rng.normal(size=k+1)*rng.choice([.5,2,8]))).astype(float); wt=rng.exponential(size=m)*(rng.random(m)>.1)
        act=np.ones(k+1,bool); bl=lambda:iter([(slice(None),X)])
        with np.errstate(all="ignore"): a=C._newton_passes(bl,act,y,wt); b=newton1(bl,act,y,wt)
        bad+=not(np.array_equal(a.coef,b[0]) and a.converged==b[1])
    print("dense fits 400, not bit-identical:",bad)
    d=make(n,40,20,10,1)
    def rs(sel,h):
        m=sel.mechanisms; cov=m.covariates; terms=(C.TREATMENT_TERM,)+cov[:nt]; _,rows,_=m._splits("full",None)[0]; fitted,_,_=m.node_status(1,rows)
        mem=[np.flatnonzero(m.eligible[:,k]&rows) for k in fitted]
        D=C._StackedDesign(d.baseline,m.observed,mem,tuple(fitted),[None if t==C.TREATMENT_TERM else cov.index(t) for t in terms],m.block_rows)
        tg=np.concatenate([m.censored[r,k] for r,k in zip(mem,fitted)]).astype(float); wt=np.concatenate([d.weights[r] for r in mem])
        t=time.time(); a=C._logistic_blocked(D,tg,wt); ta=time.time()-t; t=time.time(); b=newton1(lambda:D.blocks(a.active),a.active,tg,wt); tb=time.time()-t
        print("stack rows",tg.size,"columns",D.n_columns,"shipped %.2f s, one sweep without aliasing %.2f s"%(ta,tb),"bit-identical",np.array_equal(a.coef,b[0]) and a.converged==b[1],flush=True); raise SystemExit
    C.run_selection=rs; SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[10],random_state=0).fit(d)

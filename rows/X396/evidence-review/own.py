"""Own inputs for the AdaptiveIPTW rule, one split. Args: law start stop form"""
import sys,json,warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from dataclasses import replace
from cleverly.interventions import Stochastic
from reproduce import AdaptiveIPTW,Rule,Static,contrast,laws
from trial import addition,draws
def st(f,name):
    def p(w):
        u=f(w); return np.column_stack([1-u,u])
    return Stochastic(p,name=name,density_kind="known")
S_=lambda w:np.asarray(w["S"]).astype(float)
def go(law,i,form):
    r=np.random.default_rng([9396,i]);kw={};w=None
    n=600 if law=="small" else 3000
    S=r.choice(3,n,p=[.9,.07,.03]); X=r.normal(size=n)
    g=np.full(n,.1); q=np.array([.2,.1,.15])[S]; q=np.stack([q,q],1)
    pols=[Static(0,name="never"),Rule(lambda w:(S_(w)>0).astype(int),name="d",rule_kind="known")]
    if law=="weights": w=np.where(S==2,8.,1.); kw=dict(weights="w",mechanism_law="target")
    if law=="strata_g": g=np.array([.5,.15,.03])[S]; q=np.stack([np.array([.2,.1,.15])[S],np.array([.2,.15,.3])[S]],1)
    if law=="near_one": q=1-q*.5
    if law=="two_stoch":
        g=np.array([.5,.1,.05])[S]; pols=[st(lambda w:np.array([.3,.1,.1])[S_(w).astype(int)],"lo"),st(lambda w:np.array([.31,.5,.8])[S_(w).astype(int)],"hi")]
    if law=="null_pred": q[:]=np.where(S>0,.02,.2)[:,None]
    A=r.binomial(1,g); Y=r.binomial(1,q[np.arange(n),A])
    P=np.array([.9,.07,.03])*(np.array([1,1,8.]) if w is not None else 1); P/=P.sum()
    # truth: sum over strata of policy gap times effect
    gap=np.array([.01,.4,.7]) if law=="two_stoch" else np.array([0,1,1.])
    eff=np.array([0,.05,.15]) if law=="strata_g" else np.zeros(3)
    t=float(P@(gap*eff))
    d=pd.DataFrame(dict(Y=Y,A=A,S=S,X=X)); 
    if w is not None: d["w"]=w
    draws.clear()
    f=AdaptiveIPTW(reduced_outcome_learner=laws.DesignBasisGLM(1),simultaneous=False,form=form,random_state=i,cross_fit=True,n_folds=5,interventions=pols).fit(d,outcome="Y",treatment="A",covariates=["S","X"],treatment_probabilities=np.column_stack([1-g,g]),**kw).single()
    k,e=contrast(f)
    if not e.supplies_inference: return dict(law=law,form=form,i=i,status=str(e.inference))
    T=addition(draws[0]); z=replace(e,variance=e.variance+T,skew_interval=True); h=lambda c:int(c[0]<=t<=c[1])
    return dict(law=law,form=form,i=i,status="ok",psi=e.psi-t,main=h(e.ci),fix=h(z.ci),T=int(T>0),se0=e.variance**.5,se=z.variance**.5,w=(z.ci[1]-z.ci[0])/(e.ci[1]-e.ci[0]),rows=int(((S>0)&(A==1)).sum()))
if __name__=="__main__":
    for law in sys.argv[4].split(","):
        for i in range(int(sys.argv[1]),int(sys.argv[2])): print(json.dumps(go(law,i,sys.argv[3])),flush=True)

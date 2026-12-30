"""AdaptiveIPTW, one split, known chance: coverage of the contrast as reported, and with T formed from a record built here: mass over the declared chance, the reduced regression as the prediction, residual Y - R."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from multiprocessing import get_context
def one(a):
    import warnings;warnings.filterwarnings("ignore")
    from cleverly.estimators import AdaptiveIPTW
    from cleverly.interventions import Rule,Static
    from cleverly.inference._hidden import Node,PolicyRecord,Population,hidden_variance
    from tests.studies import adaptive_iptw_laws as laws
    law,i=a; r=np.random.default_rng([334396,law,i]); n=4000
    S=r.binomial(1,.05,n);A=r.binomial(1,.1,n);X=r.normal(size=n)
    if law==0: p=np.where(S==1,.1,.2)
    elif law==1: p=np.where(S==1,.3,.2)
    else:
        X=(r.random(n)<.1).astype(float); p=np.where(S==1,np.where(X==1,.95,.04),.2)
    truth=0. if law<2 else 0.
    Y=r.binomial(1,p); g=np.tile([.9,.1],(n,1))
    E=AdaptiveIPTW(reduced_outcome_learner=laws.DesignBasisGLM(1),simultaneous=False,random_state=i,cross_fit=True,n_folds=5,interventions=[Static(0,name="never"),Rule(lambda W:(np.asarray(W["S"])==1).astype(int),name="d",rule_kind="known")]).fit(pd.DataFrame(dict(Y=Y,A=A,S=S,X=X)),outcome="Y",treatment="A",covariates=["S","X"],treatment_probabilities=g).single().estimates
    e=next(v for k,v in E.items() if k.startswith("ate"))
    if not e.supplies_inference: return law,np.nan,np.nan,np.nan
    node=Node(A,g,g,np.ones(n,bool)); pop=Population(np.arange(n),np.ones(n),Y.astype(float),(1,None),(node,))
    d=np.column_stack([1-S,S]).astype(float); z=np.tile([1.,0.],(n,1))
    ev=lambda pol:(pol[np.arange(n),A]*Y/ .1**A/.9**(1-A)).mean()
    recs=[]
    for pol in (d,z):
        m=ev(pol); recs.append(PolicyRecord(pop,(pol,),(np.full((n,2),m),),(Y-m,),((g,g,False),)))
    T=hidden_variance(*recs,.05)
    return law,float(abs(e.psi)<=1.96*e.std_error),float(abs(e.psi)<=1.96*(e.variance+T)**.5),(1+T/e.variance)**.5
if __name__=="__main__":
    N=int(sys.argv[1])
    with get_context("spawn").Pool(4) as P: D=pd.DataFrame(P.map(one,[(l,i) for l in range(3) for i in range(N)],chunksize=5),columns=["law","plain","withT","factor"])
    print(D.groupby("law").agg(["mean","count"]).round(3).to_string())

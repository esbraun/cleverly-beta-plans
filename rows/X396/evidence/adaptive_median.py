"""Package fits of `AdaptiveIPTW` with a declared treatment chance: "treat only in S" against "never treat", one split and the median over 5.
S 5%, chance of treatment .1, risk .2 outside S and .1 in S at either level: about 2 (4,000 rows) or 3 (6,000) events among the treated rows of S.
The reduced regression is a fixed basis, as the supported rows ask. Coverage of the shown interval by label. Arguments: fits, rows. Run from the root of X334's build."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import AdaptiveIPTW
from cleverly.interventions import Rule,Static
from tests.studies import adaptive_iptw_laws as laws
def rule(W): return (np.asarray(W["S"])==1).astype(int)
def one(a):
    i,n,rep=a;r=np.random.default_rng([3533,n,i]);S=r.binomial(1,.05,n);A=r.binomial(1,.1,n);Y=r.binomial(1,np.where(S==1,.1,.2));g=np.tile([.9,.1],(n,1));X=r.normal(size=n)
    try:
        E=AdaptiveIPTW(reduced_outcome_learner=laws.DesignBasisGLM(1),simultaneous=False,random_state=i,cross_fit=True,n_folds=5,interventions=[Static(0,name="never"),Rule(rule,name="d",rule_kind="known")],**({"repeats":rep} if rep>1 else {})).fit(pd.DataFrame(dict(Y=Y,A=A,S=S,X=X)),outcome="Y",treatment="A",covariates=["S","X"],treatment_probabilities=g).single().estimates
        k,e=next((k,v) for k,v in E.items() if k.startswith("ate"));z=e.plugin_interval
        return rep,e.support.label+("" if e.supplies_inference else " withheld "+str(e.inference)),float(z[0]<=0<=z[1]),e.plugin_std_error,str(e.variance_source)
    except Exception as x: return rep,type(x).__name__+str(x)[:90],np.nan,np.nan,""
if __name__=="__main__":
    N,n=map(int,sys.argv[1:3])
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(i,n,k) for k in(1,5) for i in range(N)],chunksize=4),columns="rep label hit se source".split())
    for (k,l),g in D.groupby(["rep","label"]): print("rows",n,"splits",k,l,len(g),"covers %.3f, mean SE %.5f"%(g.hit.mean(),g.se.mean()),g.source.value_counts().to_dict())

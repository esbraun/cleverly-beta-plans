"""Package fits of the ratio of the two arms where few treated rows of one stratum carry most of the variance."""
import warnings;warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from multiprocessing import get_context
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly.estimators import TMLE
LR=lambda:LogisticRegression(C=1e6,max_iter=500)
IX=lambda:make_pipeline(PolynomialFeatures(2,interaction_only=True),LR())
L=[(1000,[.9712,.0135,.0153],[.5,.05,.5],[(.0158,.0081),(.9217,.1467),(.9449,.7658)]),(1000,[.963,.0318,.0052],[.7,.05,.9],[(.2829,.0082),(.0071,.2259),(.0684,.3442)]),(1000,[.9642,.0061,.0298],[.1,.9,.5],[(.0767,.0079),(.0154,.8318),(.0772,.0318)]),(3000,[.9768,.0072,.016],[.05,.1,.5],[(.7974,.0108),(.1537,.8974),(.4283,.0078)]),(1000,[.838,.0723,.0897],[.5,.2,.05],[(.1549,.0198),(.025,.021),(.6341,.1202)])]
def one(a):
    k,i=a;n,w,g,q=L[k];rng=np.random.default_rng([99,k,i]);S=rng.choice(3,n,p=np.array(w)/sum(w));A=rng.binomial(1,np.array(g)[S]);Y=rng.binomial(1,np.array(q)[S,A])
    f=pd.DataFrame(dict(Y=Y,A=A,S1=(S==1)*1,S2=(S==2)*1));t=np.dot(w,q)
    try:
        r=TMLE(outcome_learner=IX(),treatment_learner=LR(),cross_fit=False,simultaneous=False,random_state=0,estimands=("ate","rr")).fit(f,outcome="Y",treatment="A",covariates=["S1","S2"]).single();E=r.estimates;o=[k]
        for nm,tr in(("ATE",t[1]-t[0]),("RR",t[1]/t[0])):
            e=E[next(x for x in E if x.lower().startswith(nm.lower()))];o+=[e.support.label+("" if e.supplies_inference else " withheld"),float(e.ci[0]<=tr<=e.ci[1])]
        return o
    except Exception as x: return [k,type(x).__name__+str(x)[:60],np.nan,"",np.nan]
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(k,i) for k in range(5) for i in range(400)],chunksize=10),columns="law ate_label ate rr_label rr".split())
    print(D.groupby(["law","ate_label"]).ate.agg(["size","mean"]));print(D.groupby(["law","rr_label"]).rr.agg(["size","mean"]))

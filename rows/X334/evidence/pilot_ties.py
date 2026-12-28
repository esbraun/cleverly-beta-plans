"""Treat all against treat all except in S, where S has two parts with unlike risks and the treatment model does not tell them apart.
Learners: dummy (constant), lasso, noise (reads an unrelated covariate only), fitted (saturated). added = without the order by predicted outcome,
fixed = the rule of plan section 2. Arguments: fits, 0, law:learner ..."""
import sys,warnings;warnings.filterwarnings("ignore");sys.path.insert(0,".")
import numpy as np,pandas as pd
from dataclasses import replace
from multiprocessing import get_context
from cleverly.estimators import TMLE
from cleverly.interventions import Static,Rule
from cleverly.inference import implied_correlation
from reach_package import IX,LR
from hidden_variance import group
#      n, part shares, g by stratum(0,1,2), risks (untreated,treated)
L={"h":(6000,.0033,.05,(.1,.1,.1),[(.2,.2),(.95,.95),(.04,.04)]),"k":(6000,.0033,.05,(.1,.1,.1),[(.2,.2),(.8,.8),(.04,.04)]),"l":(10000,.002,.03,(.1,.1,.1),[(.2,.2),(.95,.95),(.04,.04)]),"w":(6000,.0033,.05,(.1,.12,.1),[(.2,.2),(.7,.9),(.05,.03)])}
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegressionCV,LogisticRegression
from sklearn.tree import DecisionTreeClassifier
class Noise(LogisticRegression):
    def fit(self,X,y,sample_weight=None): return super().fit(np.asarray(X)[:,[-1]],y,sample_weight)
    def predict_proba(self,X): return super().predict_proba(np.asarray(X)[:,[-1]])
MECH=dict(noise=lambda:Noise(C=1e6),dummy=lambda:DummyClassifier(),lasso=lambda:LogisticRegressionCV(l1_ratios=(1,),solver="saga",cv=5,Cs=8,use_legacy_attributes=False) if 0 else LogisticRegression(C=.02,l1_ratio=1,solver="liblinear"),tree=lambda:DecisionTreeClassifier(min_samples_leaf=.02,max_depth=3),fitted=LR,known=LR)
def rule(W): return ((np.asarray(W["S1"])+np.asarray(W["S2"]))==0).astype(float)
def one(a):
    key,mech,i=a;n,wa,wb,g,q=L[key];rng=np.random.default_rng([66,sum(map(ord,key)),i]);k=rng.choice(3,n,p=[1-wa-wb,wa,wb]);g=np.array(g);q=np.array(q);A=rng.binomial(1,g[k]);Y=rng.binomial(1,q[k,A]).astype(float)
    f=pd.DataFrame(dict(Y=Y,A=A,S1=(k==1)*1.,S2=(k==2)*1.,V=rng.normal(size=n)));tr=wa*(q[1,1]-q[1,0])+wb*(q[2,1]-q[2,0]);fk={}
    if mech=="known": f["g1"]=g[k];f["g0"]=1-g[k];fk=dict(treatment_probabilities={0:"g0",1:"g1"});gh=g[k]
    else: gh=pd.Series(A).groupby(k).transform("mean").to_numpy()
    if mech not in("known","fitted"): gh=MECH[mech]().fit(f[["S1","S2","V"]],A).predict_proba(f[["S1","S2","V"]])[:,1]
    lb=5/(np.sqrt(n)*np.log(n));gh=np.clip(gh,lb,1-lb)
    r=TMLE(outcome_learner=IX(),treatment_learner=MECH[mech](),cross_fit=False,simultaneous=False,estimands=None,random_state=0,interventions=[Static(1),Rule(rule,name="rule",rule_kind="known")]).fit(f,outcome="Y",treatment="A",covariates=["S1","S2","V"],**fk).single()
    e=[v for kk,v in r.estimates.items() if kk.startswith("ate")][0]
    if "[rule" in e.name: tr=-tr
    if e.components is None or not e.supplies_inference: return key,mech,"other:"+str(e.inference),*[np.nan]*9,''
    gap=(k>0)*1.;Q=pd.Series(Y).groupby([k,A]).transform("mean").to_numpy();res=Y-Q
    ad=sum(group(gap,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n) for lv,gl in((1,gh),(0,1-gh)))
    q_=lambda lv:pd.Series(np.where(A==lv,Y,np.nan)).groupby(k).transform("mean").fillna(.5).to_numpy()
    ad2=sum(group(gap,gl,np.where(A==lv,Y,np.nan),np.where(A==lv,res,0),n,None,q_(lv)) for lv,gl in((1,gh),(0,1-gh)))
    sc,sl=np.nan,""
    if i<200:
        fs=f[k>0].reset_index(drop=True);ts=tr/(wa+wb)
        try:
            z=TMLE(outcome_learner=IX(),treatment_learner=MECH[mech](),cross_fit=False,simultaneous=False,random_state=0).fit(fs[["Y","A","S1","V"]],outcome="Y",treatment="A",covariates=["S1","V"]).single()["ate"];sl=z.support.label+":"+str(z.inference)
            if z.supplies_inference and np.isfinite(z.ci[0]): sc=float(z.ci[0]<=ts<=z.ci[1])
        except Exception as x: sl="fail"
    rr=implied_correlation(e._default_variance(),e.components[0].variance,e.components[1].variance)
    b=replace(e,components=None,skew_interval=True);X=replace(b,variance=e.variance+ad);X2=replace(b,variance=e.variance+ad2);c=lambda z:float(z.ci[0]<=tr<=z.ci[1]);W=lambda z:z.ci[1]-z.ci[0]
    return key,mech,e.support.label+"|"+(str(e.support.reason)[:int(sys.argv[2])] if sys.argv[2]!="0" else ""),c(e),c(b),c(X),W(X)/W(b),W(X)/W(e),rr,c(X2),W(X2)/W(b),sc,sl
if __name__=="__main__":
    with get_context("spawn").Pool(4) as P:D=pd.DataFrame(P.map(one,[(x.split(":")[0],x.split(":")[1],i) for x in sys.argv[3:] for i in range(int(sys.argv[1]))],chunksize=5),columns="k m label mover none added len_none len_mover r fixed len_fixed static sl".split())
    for c,h in D.groupby(["k","m"],sort=False):
        print(c,len(h),h.label.value_counts().to_dict(),h.iloc[:,3:-1].mean().round(3).to_dict(),h.sl[h.sl!=""].value_counts().to_dict())
        s=h[h.label.str.startswith("supported")&~h.label.str.startswith("other")]
        if 0<len(s)<len(h): print("   supported only",len(s),s.iloc[:,3:-1].mean().round(3).to_dict())

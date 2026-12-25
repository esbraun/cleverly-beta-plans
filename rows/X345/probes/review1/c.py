import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
from cleverly.longitudinal import LTMLE,SDR,IPSI,ParametricGFormula,SequentialIPW,SequentialGComputation
import cleverly.interventions as I, cleverly.longitudinal as L
rng=np.random.default_rng(0);n=1500
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=.3*A1+rng.normal(size=n);A2=np.where(rng.random(n)<.85,A1,1-A1);a=A1+A2
f=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
def sh(tag,fn):
    try:
        r=fn(); print(tag,{q:(e.inference,round(e.psi,3),round(e.plugin_std_error,4)) for q,e in r.estimates.items()})
    except Exception as x: print(tag,type(x).__name__,str(x)[:260])
reg={"always":1,"never":0}
for kind,const in (("yesno",0.),("cost",0.),("cost",5.)):
    y=rng.gamma(2,2.5,n) if kind=="cost" else rng.binomial(1,.4,n)
    out=Lin() if kind=="cost" else Log()
    d=pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=np.where(a==0,const,y)))
    dl=d.assign(Y=np.where(A2==0,const,y))
    k=dict(outcome_learner=out,treatment_learner=Log(),random_state=1,n_folds=2,pseudo_learner=Lin())
    if kind=="cost": k["q_bounds"]=(0,100)
    t=(kind,const)
    sh(t+("LTMLE",),lambda:LTMLE(reg,reference="never",**k).fit(d,**f))
    sh(t+("SDR",),lambda:SDR(reg,reference="never",**k).fit(d,**f))
    sh(t+("IPW",),lambda:SequentialIPW(reg,reference="never",treatment_learner=Log()).fit(d,**f))
    sh(t+("SeqG",),lambda:SequentialGComputation(reg,reference="never",outcome_learner=out,pseudo_learner=Lin(),**({} if kind!="cost" else dict(q_bounds=(0,100)))).fit(d,**f))
    sh(t+("gformula",),lambda:ParametricGFormula(reg,reference="never").fit(d,**f))
    sh(t+("gformula A2==0 const",),lambda:ParametricGFormula(reg,reference="never").fit(dl,**f))
    sh(t+("IPSI, level A2=0 const",),lambda:IPSI({"up":I.Incremental(2.),"down":I.Incremental(.5)},reference="down",**k).fit(dl,**f))

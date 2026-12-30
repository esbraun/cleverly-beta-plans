"""Law inside of own4.py (a 1% site at .65 inside the index range) through the library: coverage of today's guarded projection and of guard=(). python inside_library.py draws n"""
import sys,warnings,numpy as np,pandas as pd
from multiprocessing import Pool
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from sklearn.linear_model import LogisticRegression
from tests.studies.drtmle_one_wrong import CubicLeastSquares
def go(t):
    s,n=t;warnings.simplefilter("ignore");r=np.random.default_rng([s,n]);g=r.choice([.49,.50,.51,.80,.65],n,p=[.30,.30,.30,.09,.01]);w=r.normal(size=n);v=(r.random(n)<.3)*1.;a=(r.random(n)<g)*1.;y=(r.random(n)<.5)*1.
    f=pd.DataFrame(dict(v=v,w=w,a=a,y=y,p=g,q=1-g));o=[]
    for gd in((),("Q",),("Q","g")):
        try:
            E=DRTMLE(outcome_learner=LogisticRegression(C=np.inf,max_iter=500),reduced_outcome_learner=CubicLeastSquares(),reduced_treatment_learner=LogisticRegression(),reduced_mechanism_residual_learner=CubicLeastSquares(),guard=gd,effect_modification=EffectModification(Linear(["v"]),Modifiers(["v"]),"difference"),cross_fit=False,random_state=1,simultaneous=False).fit(f,outcome="y",treatment="a",covariates=["v","w"],treatment_probabilities={0:"q",1:"p"}).single().estimates.values()
            o.append([(e.psi,e.plugin_std_error,e.inference=="influence_curve") for e in E])
        except Exception as z: o.append(type(z).__name__)
    return o
if __name__=="__main__":
    m,n=map(int,sys.argv[1:])
    with Pool(3) as p: R=p.map(go,[(s,n) for s in range(m)],4)
    sd=None
    for j,nm in enumerate(("()","Q","Q,g")):
        ok=[r[j] for r in R if not isinstance(r[j],str)];X=np.array(ok,float);b=X[...,0];se=X[...,1];sd=b.std(0) if j==0 else sd
        print(n,nm,"fits",len(ok),"interval shown",X[...,2].mean(0),"cover",(abs(b)<1.96*se).mean(0).round(3),"spread/tmle",(b.std(0)/sd).round(3),flush=True)

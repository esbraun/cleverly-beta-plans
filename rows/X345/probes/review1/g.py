import warnings,numpy as np,pandas as pd
warnings.filterwarnings("ignore")
from cleverly.longitudinal import ParametricGFormula
rng=np.random.default_rng(0);n=1500
W=rng.normal(size=n);A1=rng.binomial(1,.5,n);L1=rng.binomial(1,.3+.3*A1);A2=np.where(rng.random(n)<.85,A1,1-A1);a=A1+A2
f=dict(outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L1"]])
for kind,const in (("yesno",0.),("cost",0.),("cost",5.)):
    y=rng.gamma(2,2.5,n) if kind=="cost" else rng.binomial(1,.4,n)
    for tag,yy in (("followers of never constant",np.where(a==0,const,y)),("A2=0 constant",np.where(A2==0,const,y)),("every row constant",np.full(n,const))):
        try:
            r=ParametricGFormula({"always":1,"never":0},reference="never",random_state=1).fit(pd.DataFrame(dict(W=W,A1=A1,L1=L1,A2=A2,Y=yy)),**f)
            print(kind,const,tag,{q:(e.inference,round(e.psi,3),round(e.plugin_std_error,4)) for q,e in r.estimates.items()})
        except Exception as x: print(kind,const,tag,type(x).__name__,str(x)[:200])

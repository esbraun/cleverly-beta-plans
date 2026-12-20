"""Keep the rows and reference category fixed, change only the spelling of each level."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
import cleverly as cl
import sys
g=np.random.default_rng(669)
balanced='--balanced' in sys.argv
n=6000 if balanced else 4000
x=g.normal(size=n)
h=np.arange(n)%(120 if balanced else 80)
a=g.binomial(1,.4,n) if balanced else g.binomial(1,np.where(h<10,.93,.2))
y=g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
for target in (cl.ATT,cl.ATC):
    for ref,treated in [(0,1),(10,20),("10","20"),("0","1"),("a","b")]:
        f=pd.DataFrame(dict(x=x,h=h,a=np.where(a,treated,ref),y=y))
        d=cl.PointTreatment(outcome='y',treatment='a',adjustment=('x',),cluster='h')
        try:
            q=cl.CausalStudy(f,design=d).identify(target(reference=ref))
            r=q.estimate(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),
                     cross_fit=False,random_state=669)
            e=r[target.__name__.lower()]
            print(target.__name__,repr(ref),'expect invariant',e.psi,e.ci,e.support.label,e.effective_clusters)
        except Exception as ex: print(target.__name__,repr(ref),type(ex).__name__,str(ex)[:210])

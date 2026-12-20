"""Expected label invariance. Flip one sampling flag at a time."""
import traceback
import numpy as np
import pandas as pd
import cleverly as cl
from sklearn.linear_model import LogisticRegression
g = np.random.default_rng(669)
n = 2000
x = g.normal(size=n)
a = g.binomial(1,1/(1+np.exp(-.4*x)))
y = g.binomial(1,1/(1+np.exp(-.9*x-.5*a)))
f = pd.DataFrame(dict(A=a,Y=y,x=x,w=1+abs(x),h=np.arange(n)%80))
for kw in [{},{'weights':'w'},{'cluster':'h'},{'weights':'w','cluster':'h'}]:
    for text in [False,True]:
        d=cl.PointTreatment(outcome='Y',treatment='A',adjustment=('x',),**kw)
        df=f.assign(A=np.where(a,'yes','no')) if text else f
        try:
            q=cl.CausalStudy(df,design=d).identify(cl.ATE(reference='no' if text else 0))
            e=q.estimate(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression(),
                         cross_fit=False,random_state=669)['ate']
            print(kw,text,'expect same within pair',e.psi,e.support.label)
        except Exception as exc:
            print(kw,text,type(exc).__name__,str(exc)[:120])
            for frame in traceback.extract_tb(exc.__traceback__)[-6:]:
                print(frame.filename.split('cleverly')[-1], frame.lineno,frame.line)

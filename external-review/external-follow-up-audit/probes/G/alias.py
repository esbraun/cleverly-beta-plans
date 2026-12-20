"""An exact alias of measured treatment in a candidate negative control."""
import pandas as pd
import numpy as np
from cleverly import CausalStudy, PointTreatment, ATE
from sklearn.linear_model import LinearRegression, LogisticRegression
a,w,u=np.indices((2,2,250)).reshape(3,-1)
df=pd.DataFrame(dict(A=a,W=w,Y=a+w+u%3))
f=CausalStudy(df,design=PointTreatment(outcome="Y", treatment="A",adjustment=("W",))).estimate(
    ATE(),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),
    random_state=1776,cross_fit=False)
for c in [2*w,2*w+3*a,2*w+3*a+u%3]:
    print('expected difference',c[a==1].mean()-c[a==0].mean(),
          'variance given W',c[w==0].var())
    try:
        z=f.diagnostics.refute(tests=('negative_control_outcome',),negative_control_outcome=c,
             random_state=1776)
        print(z.summary())
        print(z.tests[0].detail)
    except Exception as e:
        print(type(e).__name__,str(e))

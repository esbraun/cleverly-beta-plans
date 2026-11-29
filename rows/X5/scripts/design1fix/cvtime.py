import time, warnings; warnings.simplefilter("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from tests.studies import _mediation_static_law as law
m=law.LAWS["S"]; f=m.draw(1800, 5)
X=f[["M1","M2","W1","W2","W3"]].to_numpy(); y=f["A"].to_numpy().astype(int)
sl=law.SplineLogistic(0); D=sl._design(X)
for C in (1e4,10,1,0.1):
    t=time.process_time(); LogisticRegression(C=C,max_iter=5000).fit(D,y); print("C",C,round(time.process_time()-t,3))
t=time.process_time(); cv=LogisticRegressionCV(Cs=np.logspace(-2,2,9),cv=5,scoring="neg_log_loss",max_iter=5000).fit(D,y); print("CV",round(time.process_time()-t,3), cv.C_)

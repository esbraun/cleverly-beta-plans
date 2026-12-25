import sys,warnings; sys.path.insert(0,"/tmp/w319/src"); warnings.simplefilter("ignore")
import numpy as np,cleverly
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
import pandas as pd
from scipy.special import expit
print(cleverly.__file__)
g=np.random.default_rng(3); J=int(sys.argv[1]); n=J*100; W=g.normal(size=n); A=(g.random(n)<expit(-1.0+.6*W)).astype(int)
d=pd.DataFrame(dict(id=np.repeat(np.arange(J),100),W=W,A1=A,Y=(g.random(n)<expit(W+.4*A)).astype(int)))
for b in ((.4,1.),(1e-3,1.)):
    f=LTMLE({"always":(1,),"never":(0,)},reference="never",g_bounds=b,n_folds=1,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False).fit(d,outcome="Y",treatment=["A1"],baseline=["W"],time_varying=[[]],id="id")
    print(b,[(k,e.inference,e.design_status) for k,e in f.estimates.items()])

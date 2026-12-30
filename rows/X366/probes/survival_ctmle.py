"""The survival C-TMLE with a selection fold of weight 0 (run from the cleverly-tmle root)."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from tests.unit.test_survival_ctmle import *
from tests.unit.test_survival_ctmle import _data, _fit, _frame
f=_frame(400,1,3,lambda w:.5*w[:,0],lambda w,a,k:-1+.5*w[:,0]-.5*a,lambda w,a,k:-2+0*w[:,0])
f["weight"]=1.; f.loc[list(make_folds(400,5,random_state=0))[1][1],"weight"]=0.
for name,g in (("full",f),("positive rows",f[f.weight>0].reset_index(drop=True))):
    r=_fit(_data(g,weights="weight"),LogisticRegression())
    print(name,{k:(round(float(e.psi),5),round(float(np.sqrt(e.variance)),5)) for k,e in list(r.estimates.items())[:4]})

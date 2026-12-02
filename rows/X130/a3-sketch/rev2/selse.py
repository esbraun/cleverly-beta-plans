import os
import sys, warnings, json; warnings.simplefilter("ignore")
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle")); sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.ensemble import HistGradientBoostingClassifier
import pilot2
from tests.studies import _learner_assessment_laws as L
COLS=list(L.COVARIATES)
def shallow(seed): return HistGradientBoostingClassifier(max_depth=2, max_iter=100, learning_rate=0.1, min_samples_leaf=40, early_stopping=False, random_state=seed)
rows=[]
for s in range(600, 600+int(sys.argv[1])):
    real=L.draw_law("L1",1000,s,slope=0.5); X=real[COLS].to_numpy(float); A=real["A"].to_numpy(int)
    folds=list(StratifiedKFold(10,shuffle=True,random_state=s).split(X,A))
    loss={}
    for kind in ("main","pairwise","spline","hgb","shallow"):
        p=np.empty(len(A))
        for tr,te in folds:
            m = shallow(s) if kind=="shallow" else pilot2.make(kind,s)
            p[te]=m.fit(X[tr],A[tr]).predict_proba(X[te])[:,1]
        p=np.clip(p,1e-6,1-1e-6); loss[kind]=-(A*np.log(p)+(1-A)*np.log(1-p))
    best=min(loss,key=lambda k: loss[k].mean())
    bestnp=min([k for k in loss if k!="pairwise"],key=lambda k: loss[k].mean())
    r={"seed":s,"best":best,"best_without_pairwise":bestnp}
    for k in loss:
        d=loss[k]-loss[best]; r[k]=(round(float(d.mean()),4), round(float(d.std(ddof=1)/np.sqrt(len(d))),4))
    rows.append(r); print(json.dumps(r),flush=True)

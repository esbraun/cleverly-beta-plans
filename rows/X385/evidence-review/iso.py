import warnings, numpy as np, pandas as pd, proto
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LinearRegression as Lin, LogisticRegression as Log
warnings.filterwarnings("ignore")
from cleverly.longitudinal import SDR
rule=DynamicRegimen("r",(lambda h:1.*(h["W"]>.65),1),rule_kind="known")
def fit(s):
    g=np.random.default_rng(s)
    n=150
    w=g.random(n)
    a,b=g.integers(2,size=(2,n))
    y=g.binomial(1,.3,n)
    f=pd.DataFrame(dict(W=w,A=a,B=np.where(y,np.nan,b),Y=y*1.,
        Z=np.where(y,np.nan,g.binomial(1,.04,n))))
    return LTMLE({"r":rule},n_folds=1,random_state=0,isotonic=True,
        outcome_learner=Lin(),treatment_learner=Log()).fit(f,outcome=["Y","Z"],
        treatment=["A","B"],baseline=["W"],time_varying=[[],[]])
for s in range(7100,7350):
    r=fit(s)
    if r.isotonic_moves:
        flat=[bool(proto.constant_levels(r.data,x)) for x in r.fits.values()]
        if sum(flat)==1 and all(e.supplies_inference for e in r.estimates.values()):
            print(s,r.isotonic_moves,flat)
            proto.install()
            print([e.supplies_inference for e in fit(s).estimates.values()],[not any(flat)]*2)
            break

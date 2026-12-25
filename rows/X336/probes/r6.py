import sys; sys.path.insert(0,"/tmp/x336"); sys.path.append("/home/user/cleverly-tmle")
from pilot import *
import warnings
from cleverly.longitudinal import BlipProjection, IPSI, SDR, LTMLE, LongitudinalData
from cleverly.msm import MSM
from tests.unit.test_replicate_weights_longitudinal import _jk1_frame
from sklearn.linear_model import LogisticRegression, LinearRegression
def show(t,fn):
    try:
        with warnings.catch_warnings(record=True) as W:
            warnings.simplefilter("always"); r=fn(); e=r.estimates
        print("==",t,[str(m.message)[:90] for m in W])
    except Exception as x: print("==",t,"RAISED",type(x).__name__,str(x)[-400:]); return
    for n,x in list(e.items()):
        if "msm" in n or "blip" in n.lower() or t.startswith("blip"): print(f"  {n:34s} {x.psi:7.3f} se={np.sqrt(x.variance):.3f} {x.inference} df={x.reference_df} ddf={x.design_df} dec={bool(x.deciding)}")
fr,des=_jk1_frame()
print(fr.head(2).to_string()); print(des)
D=dict(outcome="y",treatment=["a1","a2"],baseline=["w"],time_varying=[[],["l1"]],weights="wt")
L=dict(outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),random_state=0)
for kw in ({},dict(replicates=des)):
    show("blip "+str(list(kw)),lambda:BlipProjection([1],pseudo_learner=LinearRegression(),n_folds=1,**L).fit(LongitudinalData.from_frame(fr,**(D|kw))))

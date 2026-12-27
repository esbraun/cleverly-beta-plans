from common import *
import os,time
from cleverly.longitudinal import LTMLE, DynamicRegimen
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
rule=DynamicRegimen("rule",(lambda h: np.asarray(h["W"]).astype(int),),rule_kind="known")
def fit(d,ys,regs,ref,hz,learner=None,**kw):
    return LTMLE(regs,reference=ref,horizons=hz,simultaneous=False,random_state=0,n_folds=2,outcome_learner=learner or DecisionTreeClassifier(max_depth=3),treatment_learner=LogisticRegression(),**kw).fit(d,outcome=ys,treatment="A",baseline=["W"])
if __name__=="__main__":
    rng=np.random.default_rng(0); n=4000
    w=np.repeat([0,0,1,1],n//4); a=np.tile([0,1],n//2)
    y=np.where(a!=w,rng.random(n)<.2,0).astype(int)
    d=pd.DataFrame(dict(W=w,A=a,Y1=y))
    for m in sys.argv[1:]:
        os.environ["X347"]=m
        for al in ("iterative","one_step"):
            t=time.time(); r=fit(d,["Y1"],{"rule":rule,"ctl":0},"ctl",[1],survival_model="hazard",targeting=al,**({"step_size":.01} if al=="one_step" else {})); print(m,al,round(time.time()-t,1),[f.hazard.converged for f in r.fits.values()]); show(m,r)
    r=fit(d,["Y1"],{"rule":rule,"ctl":0},"ctl",[1]); show("itermean",r)

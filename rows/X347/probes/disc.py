from common import *
import os,json
from a import rule
from cleverly.longitudinal import LTMLE
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier,DecisionTreeRegressor
import cleverly
route,s0,reps=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
os.environ["X347"]="drop"; n=600
p={(0,0):.15,(1,1):.01,(0,1):.003,(1,0):.1}
tr=.5*(p[(1,1)]-p[(0,1)])
for s in range(s0,s0+reps):
    g=np.random.default_rng(s); w=g.integers(0,2,n); a=g.integers(0,2,n)
    y=(g.random(n)<np.vectorize(lambda i,j:p[(i,j)])(a,w)).astype(int)
    if y[(w==1)].sum(): continue
    d=pd.DataFrame(dict(W=w,A=a,Y1=y))
    kw=dict(survival_model="hazard") if route=="hz" else {}
    r=LTMLE({"rule":rule,"ctl":0},reference="ctl",horizons=[1],simultaneous=False,random_state=0,n_folds=2,outcome_learner=DecisionTreeClassifier(max_depth=3),treatment_learner=LogisticRegression(),**kw).fit(d,outcome=["Y1"],treatment="A",baseline=["W"])
    e=[r.estimates[k] for k in r.estimates if k.startswith("ate")][0]
    try: lo,hi=map(float,e.ci)
    except Exception: lo=hi=float("nan")
    print(s,route,round(e.psi,6),round(lo,6),round(hi,6),lo<=tr<=hi,e.inference,e.support.label,flush=True)

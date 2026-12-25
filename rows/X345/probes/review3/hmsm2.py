# LTMLE(msm=, survival_model="hazard"): draws in which level 0 has no event at node 2 (true hazard h2) but has events elsewhere
import warnings,numpy as np,pandas as pd,sys
warnings.filterwarnings("ignore")
from sklearn.linear_model import LogisticRegression as Log
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from cleverly.inference.influence import supplies_inference
def des(label,horizon,frame):
    return np.column_stack([np.ones(len(frame)),np.full(len(frame),float(label=="always")),np.full(len(frame),float(horizon))])
n=600; H={1:[.08]*4,0:[.08,float(sys.argv[1]),.08,.08]}
X=[];y=[]
for a in (1,0):
    S=1
    for t in range(4): S*=1-H[a][t]; X.append([1,a,t+1]); y.append(1-S)
truth=np.linalg.lstsq(np.array(X,float),np.array(y),rcond=None)[0]
res={};k=0
for s in range(int(sys.argv[2])):
    rng=np.random.default_rng(s);W=rng.normal(size=n);A=rng.binomial(1,.5,n)
    T=np.full(n,4);E=np.zeros(n,int);risk=np.ones(n,bool);n2=0
    for t in range(1,5):
        h=np.where(A==1,H[1][t-1],H[0][t-1]); e=risk&(rng.random(n)<h);T[e]=t;E[e]=1;risk&=~e
        if t==2: n2=(e&(A==0)).sum()
    if n2: continue
    k+=1
    d={"W":W}
    for t in range(1,5): d[f"Y{t}"]=((T<=t)&(E==1)).astype(int); d[f"A{t}"]=np.where(T<t,np.nan,A)
    r=LTMLE({"always":1,"never":0},msm=MSM(design=des,terms=("(intercept)","trt","t"),design_kind="known"),outcome_learner=Log(),treatment_learner=Log(),random_state=1,n_folds=1,survival_model="hazard",targeting="one_step").fit(pd.DataFrame(d),outcome=["Y1","Y2","Y3","Y4"],treatment=["A1","A2","A3","A4"],baseline=["W"],time_varying=[[],[],[],[]])
    for (q,e),t in zip(r.estimates.items(),truth):
        sh=supplies_inference(e.inference); lo,hi=e.ci if sh else (np.nan,)*2; res.setdefault(q,[]).append((sh,lo<=t<=hi,e.inference))
print("draws with an empty cell",k,"truth",truth.round(3))
for q,z in res.items(): print(q,"shown",sum(x[0] for x in z),"covered",sum(x[1] for x in z),{x[2] for x in z})

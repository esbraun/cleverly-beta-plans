"""adv.py LAW ENGINE N BOUND FOLDS REPS I K: raw zeros under three readings, against the in-sample unclipped fit"""
import sys,os,warnings; sys.path.insert(0,'.'); warnings.simplefilter("ignore"); sys.path.insert(0,'.')
for v in ("OMP","OPENBLAS","MKL"): os.environ[v+"_NUM_THREADS"]="1"
os.environ["CLEVERLY_NUM_THREADS"]="1"
import numpy as np,pandas as pd
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.pipeline import make_pipeline
from sklearn.compose import make_column_transformer
from cleverly.longitudinal import LTMLE,SDR
sys.path.insert(0,'/tmp/ev'); from cap import caps; from zlib_ import zstat
from cleverly.inference.influence import omitted_ratio
from tests.discrete_law_hazard_time_varying import CellProbabilities
L,E,N,B,F,RP,I,K=sys.argv[1:]; N=int(N);B=float(B);F=int(F);RP=int(RP);I=int(I);K=int(K)
ps=None
if L=="many": # 8 thin strata, 26 small, one large
    ps=np.r_[np.full(8,.30/8),np.full(26,.02/26),.68]; gs=np.r_[np.full(8,.082),np.full(26,.35),.6]; th=np.r_[np.ones(8),np.zeros(27)]
elif L=="even": # 10 thin strata only
    ps=np.r_[np.full(10,.03),.7]; gs=np.r_[np.full(10,.082),.6]; th=np.r_[np.ones(10),0]
elif L=="tree": # smooth covariate, deep trees
    ps=None
if L.startswith("D"): # D:p:g, thin cell S=1 beside a large one, every nuisance a cell mean
    from scipy.special import expit
    from tests.discrete_law_hazard_time_varying import CellMeans
    _,p_,g_=L.split(":"); p_=float(p_); g_=float(g_); ps=None
    pl=lambda s,a:expit(-.2+.6*s+.8*a); py=lambda s,a,l,b:expit(-.5+.5*s+.4*a+.5*b+.6*l)
def law(g):
    if L.startswith("D"):
        S=(g.random(N)<p_)*1; q=np.where(S==1,g_,.6); a=(g.random(N)<q)*1; l=(g.random(N)<pl(S,a))*1; b=(g.random(N)<q)*1
        return pd.DataFrame(dict(W=S,A1=a,L2=l,A2=b,Y=(g.random(N)<py(S,a,l,b))*1))
    if ps is not None:
        W=g.choice(len(ps),N,p=ps); q=gs[W]; t=th[W]; W=W.astype(float)
    else:
        W=g.random(N); t=(W<.25)*1.; q=np.where(t==1,.09,.6)
    a=(g.random(N)<q)*1; b=(g.random(N)<q)*1; y=(g.random(N)<.25+.3*t+.1*a+.1*b)*1
    return pd.DataFrame(dict(W=W,A1=a,A2=b,Y=y))
truth=.45+.3*(.30 if ps is not None and L!="even" else .30 if L=="even" else .25)
if L.startswith("D"): truth=sum(w*sum((pl(s,1) if l else 1-pl(s,1))*py(s,1,l,1) for l in (0,1)) for s,w in ((0,1-p_),(1,p_)))
T=CellProbabilities() if L!="tree" else DecisionTreeClassifier(min_samples_leaf=8,random_state=0)
def fit(d,b,f,t=T): return (LTMLE if E=="tmle" else SDR)({"never":(0,0),"always":(1,1)},reference="never",g_bounds=(b,1.),n_folds=f,outcome_learner=CellMeans() if L[0]=="D" else LogisticRegression(),pseudo_learner=CellMeans() if L[0]=="D" else LinearRegression(),treatment_learner=t,simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"],time_varying=[[],["L2"] if L[0]=="D" else []])
if L in ("tree1","quiet","quietc"):
    P1={"tree1":(.15,.02,.4,.55,.25,.1),"quiet":(.03,.03,.5,.9,.03,0.),"quietc":(.03,.03,.5,.9,.03,0.)}[L]
    def law(g):
        W=g.random(N); t=W<P1[0]; a=(g.random(N)<np.where(t,P1[1],P1[2]))*1; y=(g.random(N)<np.where(t,P1[3],P1[4])+P1[5]*a)*1
        return pd.DataFrame(dict(W=W if L=="tree1" else t*1.,A1=a,Y=y))
    truth=P1[0]*P1[3]+(1-P1[0])*P1[4]+P1[5]
    from sklearn.dummy import DummyClassifier,DummyRegressor
    def fit(d,b,f,t=(DecisionTreeClassifier(min_samples_leaf=10,random_state=0) if L=="tree1" else CellProbabilities())): return (LTMLE if E=="tmle" else SDR)({"never":(0,),"always":(1,)},reference="never",g_bounds=(b,1.),n_folds=f,outcome_learner=LogisticRegression() if L!="quiet" else DummyClassifier(),pseudo_learner=LinearRegression(),treatment_learner=t,simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1"],baseline=["W"],time_varying=[[]])
rows=[]
for r in range(I,RP,K):
    d=law(np.random.default_rng([340,9,r])); out={}
    try:
        f=fit(d,B,F); K_=caps(f); u=fit(d,1e-6,1,CellProbabilities() if not L.startswith("tree") else DecisionTreeClassifier(max_leaf_nodes=2,random_state=0))
    except Exception as e: print(repr(e)[:200]); continue
    x=f["ey_regimen[always]"]; k=K_["ey_regimen[always]"]; o=u["ey_regimen[always]"]; fr=[q for q in f.fits.values() if q.regimen.label=="always"][0]
    lo,hi=x.plugin_interval; l2,h2=o.plugin_interval
    rows.append({"est":"always","R":x.bound_ratio,"z":zstat(x.influence_curve,x.omitted_curve)[1],"cap":k["rms"],"capmax":k["max"],"mass":k["mass"],"clip":f._max_truncated(fr)[0],"cov":int(lo<=truth<=hi),"open":int(l2<=truth<=h2)})
os.makedirs('/tmp/ev/capadv',exist_ok=True)
D=pd.DataFrame(rows); D.to_parquet(f"/tmp/ev/capadv/{L}_{E}_{N}_{B}_{F}_a.parquet")

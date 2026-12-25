"""Pilot of the score cells: continuous outcome, declared propensity, few untreated rows at S=1. New RD coordinate by rd.py's construction."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
import rd, cleverly.effect_curves as ec
from cleverly.learners import GLM
from cleverly.inference._projection_leverage import DecidingCombination
from cleverly.inference.influence import deciding_reference
from scipy import stats
from multiprocessing import Pool
def one(x):
    q,seed=x; rng=np.random.default_rng([91,seed]); n=2000
    s=(rng.permutation(n)%2).astype(float); w,x2=rng.normal(size=n),rng.uniform(-1,1,n); p=np.where(s==1,q,.5); a=rng.binomial(1,p)
    y=.5*w+a*(.4+.5*s+.5*w+.6*x2)+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,S=s,W=w,X=x2,p1=p,p0=1-p)); rd.HOLD.clear()
    T=np.array([.4,.9]); ate=.65; truth=dict(rd=.5-.9+ate**2,cal=.5)
    e=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","X","S"),treatment_probabilities={1:"p1",0:"p0"})).identify(ConditionalContrast(Modifiers(["S"]))).assess_score("S",computed_from=["S"],score_kind="external",outcome_learner=GLM(),treatment_learner=GLM(family="binomial"),outcome_by_arm=True,n_folds=5,random_state=0,q_bounds=(-14.,14.),g_bounds=(1e-6,1-1e-6)).estimates
    c=rd.HOLD[0]; out=[]
    r=e["risk_difference"]; b=r.psi-truth["rd"]; se0=np.sqrt(r.variance); comb=DecidingCombination(c.design,np.array([0,0,1.])); st,df=deciding_reference((comb,)); se=np.sqrt(np.var(c.curve[:,2],ddof=1)/n)
    t=1.96 if df is None else stats.t.ppf(.975,df)
    out.append((q,"rd",b,se0,abs(b)<=1.96*se0,se,comb.deciding_df,st is None and abs(b)<=t*se))
    v=e["calibration[S]"]; b=v.psi-.5; out.append((q,"cal",b,np.nan,np.nan,np.sqrt(v.variance),v.stamped_df or np.inf,v.ci[0]<=.5<=v.ci[1])); return out
if __name__=="__main__":
    R=int(sys.argv[1])
    with Pool(4) as p: rows=sum(p.imap_unordered(one,[(q,s) for q in map(float,sys.argv[2:]) for s in range(R)],8),[])
    d=pd.DataFrame(rows,columns="q est err se0 cov0 se df cov".split()); d["cov0"]=d.cov0.astype(float)
    g=d.groupby(["q","est"]).agg(n=("err","size"),bias=("err","mean"),sd=("err","std"),old=("se0",lambda x:np.sqrt(np.mean(x**2))),covold=("cov0","mean"),new=("se",lambda x:np.sqrt(np.mean(x**2))),df=("df","median"),cov=("cov","mean")); print(g.round(3).to_string())

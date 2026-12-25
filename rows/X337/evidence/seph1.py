"""Separable effects and the one-step hazard walk, tree hazards, two causes: today's pair against floor = smallest rule over causes and arms, ceiling .9995."""
import sys; from haz import *; import cleverly.longitudinal.separable as sm, cleverly.longitudinal.hazard as hm
from cleverly.interventions import *; from cleverly.longitudinal import *
try: from cleverly.longitudinal import Separable
except ImportError: from cleverly.interventions import Separable
from sklearn.tree import DecisionTreeClassifier
F=[None]
for C in (sm.SeparableInputs,hm.HazardInputs):
    def mk(old): return property(lambda s: old.fget(s) if F[0] is None else (float(np.log(F[0]/(1-F[0]))),float(np.log(.9995/.0005))))
    C.bounds=mk(C.bounds)
_w=sm.__dict__
T=3; H1=float(sys.argv[5]); mode,n,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
def rule(ev,N): return np.inf if ev==0 else ev/N/(np.sqrt(ev)*max(1,np.log(ev)))
for s in range(a,b):
    r=np.random.default_rng(s); w=np.clip(r.normal(size=n),-3,3); A=(r.random(n)<ex(w)).astype(float); d={"W":w,"A":A}; al=np.ones(n,bool); y=np.zeros(n); x=np.zeros(n); N=np.zeros(2)
    for t in range(1,T+1):
        for k in (0,1): N[k]+=(al&(A==k)).sum()
        D=al&(r.random(n)<(H1 if t==1 else 1)*.004*np.exp(.9*w)); R=al&~D&(r.random(n)<np.minimum((H1 if t==1 else 1)*.02*np.exp(.8*w+.4*A),.8)); x=np.where(D,1.,x); y=np.where(R,1.,y); al&=~(D|R)
        if t==1: f1=min([5e-4]+[rule(z[A==k].sum(),N[k]) for z in (x,y) for k in (0,1)])
        d[f"D{t}"]=x.copy(); d[f"R{t}"]=y.copy()
    fl=min([f1]+[rule(z[A==k].sum(),N[k]) for z in (x,y) for k in (0,1)]); o=[]
    reg={"a0":0,"a1":1} if mode=="onestep" else {"a0":0,"sep":Separable(arms={"death":0,"relapse":1},first="death")}
    for F[0] in (None,fl/20):
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res=LTMLE(reg,reference="a0",horizons=[1,T],survival_model="hazard",targeting="one_step",step_size=.02,n_folds=2,random_state=0,outcome_learner=DecisionTreeClassifier(random_state=0),treatment_learner=G(False),simultaneous=False).fit(pd.DataFrame(d),outcome={"death":[f"D{t}" for t in range(1,T+1)],"relapse":[f"R{t}" for t in range(1,T+1)]},treatment="A",baseline=["W"])
        ks=[k for k in res.estimates if k.startswith("cif_regimen[")]; o+=[res.estimates[k].psi for k in ks]+[float(all(getattr(f,"hazard",None) is None or f.hazard.converged for f in res.fits.values()))]
    if s==a: print("#",[k for k in ks if " vs " not in k],fl)
    print(s,*o,flush=True)

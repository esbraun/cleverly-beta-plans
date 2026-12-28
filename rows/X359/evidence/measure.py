"""X359: coverage of the shown interval, and what the fit says about itself. cleverly-tmle at the commit in results.txt, shipped code.
Laws, all with declared treatment probabilities, modifiers age (N(50,10), as recorded) and sex, one more covariate W, basis (1, age, sex):
  (laws two and strong, with twice its coefficients, instead: cover.py of X356, modifiers V and W, both continuous, basis (1, V, W), a logistic rule in both)
  trial: probability 1/2;  strata: 1/3, 1/2, 2/3 by site;  score: a logistic rule in age and W.
Outcome regression: main-effects GLM, which omits the interactions of the law. Reduced learners: linear, cubic (the registered study's classes) or tree (40 rows a leaf).
python measure.py out.jsonl draws first_seed laws outcomes learners sizes [canon]   (comma lists; needs PYTHONPATH=<cleverly-tmle>)"""
import os,sys,json,warnings,time
os.environ["OMP_NUM_THREADS"]="1"
from multiprocessing import Pool
import numpy as np,pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression,LogisticRegression
from sklearn.tree import DecisionTreeRegressor,DecisionTreeClassifier
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"../../X356/evidence"))
if "canon" in sys.argv[8:]: import canon
from cleverly.estimators import DRTMLE
from cleverly.effect_modification import EffectModification
from cleverly.bases import Linear,Modifiers
from cleverly.validation import score_check
from tests.studies import drtmle_one_wrong as L
TWO=("two","strong");MOD=lambda law:["V","W"] if law in TWO else ["age","sex"]
def draw(law,out,n,r):
    if law in TWO:
        k=1 if law=="two" else 2
        V,W=r.normal(size=(2,n));g=expit(.6*V-.4*W);A=(r.random(n)<g)*1.
        m=(lambda a:expit(k*(.5*V+.5*W+.75*V*W+a*(.5+.5*V+.25*W)))) if out=="binary" else (lambda a:V+W+1.5*V*W+a*(1+V+.5*W))
        return pd.DataFrame(dict(Y=(r.random(n)<m(A))*1. if out=="binary" else m(A)+r.normal(size=n),A=A,V=V,W=W,p0=1-g,p1=g)),m(1)-m(0)
    age=r.normal(50,10,n);sex=r.binomial(1,.5,n)*1.;W=r.normal(size=n);site=r.integers(0,3,n)
    g=np.full(n,.5) if law=="trial" else np.array([1/3,.5,2/3])[site] if law=="strata" else expit(.04*(age-50)+.5*W)
    A=(r.random(n)<g)*1.;z=(age-50)/10
    eta=lambda a:-.4+.4*z+.5*sex+.8*W+.6*z*W+a*(.4+.5*z-.4*sex)
    m=(lambda a:expit(eta(a))) if out=="binary" else (lambda a:20+5*eta(a))
    Y=(r.random(n)<m(A))*1. if out=="binary" else m(A)+r.normal(0,5,n)
    return pd.DataFrame(dict(Y=Y,A=A,age=age,sex=sex,W=W,s1=(site==1)*1.,s2=(site==2)*1.,p0=1-g,p1=g)),m(1)-m(0)
def truth(out,law="trial",_c={}):
    if law in TWO and out!="binary": return np.array([1,1,.5])
    law=law if law in TWO else "trial"
    if (law,out) not in _c:
        G=np.zeros((3,3));b=np.zeros(3)
        for s in range(8):
            f,t=draw(law,out,1_000_000,np.random.default_rng(10**6+s));x=np.column_stack([np.ones(len(f)),f.V,f.W] if law in TWO else [np.ones(len(f)),f.age-50,f.sex]);G+=x.T@x;b+=x.T@t
        c=np.linalg.solve(G,b);c[0]-=50*c[1]*(law not in TWO);_c[law,out]=c
    return _c[law,out]
def reduced(k):
    if k=="linear": a,b,c=LinearRegression(),LogisticRegression(C=np.inf,max_iter=500),LinearRegression()
    if k=="cubic": a,b,c=L.CubicLeastSquares(),L.CubicLogistic(),L.CubicLeastSquares()
    if k=="tree": a,b,c=DecisionTreeRegressor(min_samples_leaf=40),DecisionTreeClassifier(min_samples_leaf=40),DecisionTreeRegressor(min_samples_leaf=40)
    return dict(reduced_outcome_learner=a,reduced_treatment_learner=b,reduced_mechanism_residual_learner=c)
def fit(f,out,law,**kw):
    q=LogisticRegression(C=np.inf,max_iter=2000) if out=="binary" else LinearRegression()
    return DRTMLE(outcome_learner=q,cross_fit=False,simultaneous=False,random_state=0,effect_modification=EffectModification(Linear(MOD(law)),Modifiers(MOD(law)),"difference"),**kw).fit(f,outcome="Y",treatment="A",covariates=["V","W"] if law in TWO else ["age","sex","W"]+(["s1","s2"] if law=="strata" else []),treatment_probabilities={0:"p0",1:"p1"}).single()
def read(r,rec,b0):
    E=list(r.estimates.values());rec.update(psi=[float(e.psi) for e in E],se=[float(e.plugin_std_error) for e in E],status=[e.inference for e in E])
    try: ci=[tuple(map(float,e.ci)) for e in E];rec["cover"]=[bool(a<=t<=b) for (a,b),t in zip(ci,b0)];rec["width"]=[b-a for a,b in ci]
    except Exception as z: rec["ci_error"]=type(z).__name__
    c=score_check(r);bad=[x for x in c.rows if not x.passed and x.kind not in("identity","diagnostic")]
    rec["pass"]=not bad;rec["worst"]=max([x.score/x.threshold for x in bad if x.threshold>0],default=0.);rec["failed"]=[x.name for x in bad]
    s=[getattr(e,"support",None) for e in E];rec["support"]=[str(getattr(x,"value",getattr(x,"label",x)))[:60] for x in s]
GUARD=dict(dr=("Q","g"),Q=("Q",),g=("g",));FITS=os.environ.get("FITS","tmle,dr").split(",")   # FITS=tmle,dr,Q,g: guards to fit
def go(t):
    law,out,k,n,s=t;f,_=draw(law,out,n,np.random.default_rng([s,n]));b0=truth(out,law);o=dict(law=law,out=out,learner=k,n=n,seed=s,fits={})
    for name in FITS:
        rec={};t0=time.time()
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            try:
                r=fit(f,out,law,**(dict(guard=()) if name=="tmle" else dict(guard=GUARD[name],**reduced(k))));read(r,rec,b0)
                x=next(iter(r.fluctuations.values())).reduction
                if x is not None: rec.update(exit=x.exit_reason,failure=x.failure,converged=bool(x.converged),rounds=x.rounds,ill=x.ill_conditioned,trace=[list(map(float,v)) for v in x.trace[-2:]])
            except Exception as z: rec["error"]=f"{type(z).__name__}: {z}"[:300]
        rec["warn"]=sorted({x.category.__name__ for x in w});rec["sec"]=round(time.time()-t0,2);o["fits"][name]=rec
    return o
if __name__=="__main__":
    out,m,s0=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);laws,outs,ks,ns=[x.split(",") for x in sys.argv[4:8]]
    J=[(l,o,k,int(n),s0+s) for s in range(m) for l in laws for o in outs for k in ks for n in ns]
    for l in laws:
        for o in outs: truth(o,l)
    with Pool(4) as p,open(out,"a") as h:
        for o in p.imap_unordered(go,J,2): h.write(json.dumps(o)+"\n");h.flush()

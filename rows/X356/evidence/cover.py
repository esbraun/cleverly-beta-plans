"""X356: the declared-mechanism interval when the axes have no limit. Basis (1, V, W) with V, W independent standard normals, so the population has an exact tie;
an outcome regression that omits V*W; reduced learners linear or tree. ate: the arm-mean contrast with the same learners. python cover.py draws n first_seed kinds [fits]"""
import sys,warnings,numpy as np,pandas as pd
from multiprocessing import Pool
from scipy.special import expit
import canon as C,size as S
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures,StandardScaler
from sklearn.linear_model import LogisticRegression
def cubic():
    f=lambda m:make_pipeline(StandardScaler(),PolynomialFeatures(3,include_bias=False),StandardScaler(),m)
    return dict(reduced_outcome_learner=f(S.LinearRegression()),reduced_treatment_learner=f(LogisticRegression(C=np.inf,max_iter=2000)))
LEARN=dict(cubic=cubic)
def go(t):
    kind,n,s=t;r=np.random.default_rng(70000+s);V,W=r.normal(size=(2,n));g=expit(.6*V-.4*W);A=(r.random(n)<g)*1.;o={}
    f=pd.DataFrame(dict(V=V,W=W,A=A,Y=V+W+1.5*V*W+A*(1+V+.5*W)+r.normal(size=n),p0=1-g,p1=g))
    for b in(sys.argv[5].split(",") if len(sys.argv)>5 else("raw","canon","tmle")):
        C.CFG.update(BASIS="canon" if b=="canon" else "raw",B=np.eye(3),DIGITS=10)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            z=S.DRTMLE(outcome_learner=S.LinearRegression(),simultaneous=False,cross_fit=False,q_bounds=(-40.,40.),g_bounds=(.001,.999),random_state=0,**(dict(estimands=("ate",)) if b=="ate" else dict(effect_modification=S.EffectModification(S.Linear(["V","W"]),S.Modifiers(["V","W"]),"difference"))),**(dict(guard=()) if b=="tmle" else LEARN[kind]() if kind in LEARN else S.learners(kind))).fit(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"}).single()
        E=list(z.estimates.values());T=np.eye(1) if b=="ate" else C.LAST["T"];ic=np.column_stack([e.influence_curve for e in E])@T.T
        o[b]=np.r_[T@[e.psi for e in E],ic.std(0,ddof=1)/np.sqrt(n)]
    return kind,o
if __name__=="__main__":
    m,n,s0=map(int,sys.argv[1:4]);R={}
    with Pool(4) as p:
        for k,o in p.imap_unordered(go,[(k,n,s0+s) for k in sys.argv[4].split(",") for s in range(m)],4):
            for b,v in o.items(): R.setdefault((k,b),[]).append(v)
    for k,v in sorted(R.items()):
        v=np.array(v);q=v.shape[1]//2;d=v[:,:q]-[1,1,.5][:q];se=v[:,q:]
        print(*k,f"n {n} draws {len(v)} | bias/sd",np.round(d.mean(0)/d.std(0,ddof=1),2),"| mean SE/sd",np.round(se.mean(0)/d.std(0,ddof=1),3),"| IQR sd/sd",np.round(np.subtract(*np.percentile(d,[75,25],0))/1.349/d.std(0,ddof=1),2),"| coverage",np.round((abs(d)<1.96*se).mean(0),3),flush=True)

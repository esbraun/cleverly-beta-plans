import sys,os; os.environ["OPENBLAS_NUM_THREADS"]="1"
sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import numpy as np, pandas as pd, warnings
from joblib import Parallel, delayed
from scipy.special import expit
KEEP=["main","none","T0","T0.01","T0.04","T0.1"]
# few clusters (or rows), rare yes/no outcomes whose risk spans many decades; point fits, blips, SDR
def draw(rng,J,m,kind):
    import numpy as np, pandas as pd; from scipy.special import expit
    size=np.maximum(5,(m*np.exp(rng.normal(0,.4,J))).astype(int)) if J else np.ones(600 if kind!="rows_small" else 200,int)
    G=len(size); c=np.repeat(np.arange(G),size); n=c.size; u=rng.normal(0,.5,G)[c] if J else 0.
    W=rng.normal(size=n)+u; V=(rng.random(G)<.25)[c].astype(float) if J else (rng.random(n)<.08).astype(float); X=rng.uniform(-1,1,n)
    A1=rng.binomial(1,.4,n); L2=.5*W+.4*A1+rng.normal(size=n); A2=rng.binomial(1,.4,n)
    y=rng.binomial(1,expit(-3.2+2.2*W-.5*A1+.5*V+(.5*L2-.4*A2 if kind in("ltmle","sdr","blip") else 0)))
    f=pd.DataFrame(dict(W=W,X=X,V=V,R=(rng.random(n)<.3)*1.,A=A1,A1=A1,L2=L2,A2=A2,Y=y.astype(float)))
    if J: f["id"]=c
    return f
def run(kind,J,m,x):
    import numpy as np, warnings
    import cand,trans
    from cleverly.estimators import TMLE; from cleverly.learners import GLM
    from cleverly.msm import MSM; from cleverly.bases import Linear, Modifiers
    from cleverly.effect_modification import EffectModification
    from cleverly.longitudinal import LTMLE,SDR,BlipProjection
    from tests.studies import projection_thin_cells_law as P
    cand.ACTIVE={k:cand.MODES[k] for k in KEEP}; cand.OUT.clear(); warnings.simplefilter("ignore")
    f=draw(np.random.default_rng([380,len(kind),J,x]),J,m,kind); roles=dict(id="id") if J else {}
    try:
        if kind in("ltmle","sdr","blip"):
            s=dict(outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),n_folds=3,random_state=1,simultaneous=False)
            r=dict(outcome="Y",treatment=["A1","A2"],baseline=["W","V"],time_varying=[[],["R","L2"]],**roles)
            M=BlipProjection([1,2],features={1:["V"],2:["R"]},**s) if kind=="blip" else (SDR if kind=="sdr" else LTMLE)(dict(P.REGIMENS),msm=P.duration_model(),**s)
            M.fit(f,**r)
        else:
            s=dict(msm=MSM.linear(modifiers=["V"],link="logit" if kind=="logit" else "identity")) if kind in("msm","logit","rows_small") else dict(effect_modification=EffectModification(Linear(["V","X"]),Modifiers(["V","X"]),"log_ratio" if kind=="ratio" else "difference"))
            TMLE(outcome_learner=GLM(),treatment_learner=GLM(),cross_fit=kind!="insample",n_folds=3,random_state=1,simultaneous=False,**s).fit(f,outcome="Y",treatment="A",covariates=["W","X","V"],**roles)
    except Exception as e:
        if not cand.OUT: return repr(e)[:100]
    return [(o["modes"],o["stats"]) for o in cand.OUT]
if __name__=="__main__":
    N=int(sys.argv[1])
    for kind in ("msm","logit","difference","ratio","insample","ltmle","sdr","blip","rows_small"):
        for J in ((12,25) if kind!="rows_small" else (0,)):
            out=Parallel(n_jobs=4)(delayed(run)(kind,J,40,x) for x in range(N))
            ok=[c for o in out if not isinstance(o,str) for c in o]; bad=[o for o in out if isinstance(o,str)]
            if not ok: print(kind,J,"none",bad[:1]); continue
            nm=np.array([max([s["norm"] for s in st] or [0]) for _,st in ok]); eg=np.array([max([s["eig"] for s in st] or [0]) for _,st in ok])
            line=f"{kind:10s} J{J} n={len(ok)} bad={len(bad)} {bad[:1]} norm q50/99/max {np.quantile(nm,.5):.1f}/{np.quantile(nm,.99):.1f}/{nm.max():.1f} eig max {eg.max():.1f}"
            print(line)
            for k in KEEP:
                q=np.concatenate([m[k]["se"]/np.maximum(m["none"]["se"],1e-300) for m,_ in ok]); df=np.concatenate([m["main"]["df"] for m,_ in ok]); lo=np.concatenate([m[k]["lost"] for m,_ in ok]); l0=np.concatenate([m["main"]["lost"] for m,_ in ok])
                s=(df>=2)&(l0<=.01); print(f"     {k:6s} SE/none >2 {np.mean(q[s]>2):.4f} >5 {np.mean(q[s]>5):.4f} max {q[s].max():.1f} newly withheld {np.mean(lo[s]>.01):.4f}")

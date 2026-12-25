"""Survival C-TMLE with a few events per arm and visit: selection and estimate, per draw."""
from common import *
from sklearn.linear_model import LogisticRegression
from cleverly.longitudinal import SurvivalCTMLE, LongitudinalData
D,n,rate=int(sys.argv[1]),int(sys.argv[2]),float(sys.argv[3])
for s in range(D):
    r=np.random.default_rng(s); W=r.normal(size=(n,3)); a=r.binomial(1,ex(1.0*W[:,0]+.6*W[:,1]))
    h=rate*np.exp(.8*W[:,1]+.5*W[:,2]+.3*a); y1=r.random(n)<h; y2=y1|(r.random(n)<h)
    d=pd.DataFrame(dict(W1=W[:,0],W2=W[:,1],W3=W[:,2],A=a,Y1=y1.astype(int),Y2=y2.astype(int)))
    try: f=SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[2],random_state=0,simultaneous=False).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W1","W2","W3"])
    except Exception as e: print(s,type(e).__name__,str(e)[:150]); continue
    e=f["ate_regimen[a1 vs a0 @ t=2]"]
    c=[int(((d.A==k)&(d[y]==1)).sum()) for k in (0,1) for y in ("Y1","Y2")]
    try: steps=[str(v)[:60] for v in f.selection.steps.values()]
    except Exception: steps=""
    print(s,"events",c,f"psi {e.psi:.7f} se {e.plugin_std_error:.7f}",steps)

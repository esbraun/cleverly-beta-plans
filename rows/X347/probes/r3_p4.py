# neighbour beside an empty regimen: does the floor move it? tree learner, rare control stratum
import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
import e as _e
from sklearn.tree import DecisionTreeClassifier
_e.LR=lambda: DecisionTreeClassifier(max_depth=3)
W=np.where
for s in range(8):
    g=np.random.default_rng(s); n=600; w=g.integers(0,4,n); a=g.integers(0,2,n)
    r1=DynamicRegimen("rule",(lambda h: (np.asarray(h["W"])>=2).astype(int),),rule_kind="known")
    f=a==(w>=2)
    c=panel(g,n,[W(f,0,W(w==0,.0,.12)),W(f,0,.1)])
    # control: always 1 ; its W<2 rows are non-followers with events, W>=2 followers none
    d=pd.DataFrame(dict(W=w,A=a,**{f"Y{i+1}":(c[:,i]>0).astype(int) for i in range(2)}))
    os.environ["X347"]="drop"; out=[]
    for al in ("iterative","one_step"):
      x=[]
      for R in ({"rule":r1,"ctl":1},{"ctl":1}):
        r=mk(R,"ctl",[1,2],targeting=al).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"])
        e=r.estimates["risk_regimen[ctl @ t=2]"]; fl=[v.hazard.outcome_floor.lower for v in r.fits.values()]; x.append((e.psi,e.plugin_std_error,fl[-1],all(v.hazard.converged for v in r.fits.values())))
      out.append((al,(x[0][0]-x[1][0])/x[1][1],x[0][2:],x[1][2:],x[1][0]))
    print(s,*out,flush=True)

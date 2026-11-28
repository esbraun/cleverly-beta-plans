import warnings, sys, numpy as np
import tests.studies.few_cluster_floor_tmle as m
from cleverly.estimators import TMLE
from cleverly.learners import GLM
warnings.simplefilter("ignore")
def fit(frame, known, est):
    roles={"outcome":"Y","treatment":"A","covariates":["W1","W2"],"id":"cluster"}
    if known: roles["treatment_probabilities"]={1.0:"g1",0.0:"g0"}
    s=dict(outcome_learner=m.outcome_learner(),treatment_learner=GLM(family="binomial"),targeting_scheme="pooled",
           estimands=("ey0","ey1","ate"),simultaneous=False,g_bounds=m.G_BOUNDS if known else "auto",max_iter=100,tol=1e-10,random_state=0,cross_fit=False)
    return TMLE(**s).fit(frame,**roles).single()
R=int(sys.argv[1])
for law in ("equal10","unequal_informative"):
  for J in (6,10):
    for known in (True,False):
      rat={k:[] for k in ("ey0","ey1","ate")}
      for r in range(R):
        f=m.draw(law,J,m.draw_seed(law,J,r,"pilot"))
        try: res=fit(f,known,None)
        except Exception: continue
        n=len(f)
        try:
            vals=[]
            for k in rat:
                e=res[k]; ic=np.asarray(e.influence_curve,float)
                vals.append((k,ic.std(ddof=1)/np.sqrt(n),e.std_error))
        except Exception: continue
        for k,a,b in vals: rat[k].append((a,b))
      out=[]
      for k,v in rat.items():
        a=np.array(v); out.append(f"{k} meanIID/meanCL {a[:,0].mean()/a[:,1].mean():.3f}")
      print(law,J,"known" if known else "est",len(v)," ".join(out),flush=True)

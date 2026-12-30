import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd()]
from routes import *
import cleverly; print("==", cleverly.__file__)
r=np.random.default_rng(5); b=frame(np.arange(40)); pos=r.choice(N,26,replace=False); b["wt"]=0.; b.loc[pos,"wt"]=1.
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    e=go(b,targeting_scheme="fold",cv_evaluation=True,estimands=("ate",),n_bootstrap=60,random_state=0,g_bounds=(.05,.95)).single()
q=e.bootstrap
for k in dir(q):
    if k.startswith("_"): continue
    try: v=getattr(q,k)
    except Exception as x: v=type(x).__name__
    if callable(v): continue
    if isinstance(v,dict): v={a:(int(np.isnan(np.asarray(c,float)).sum()) if np.size(c)>5 else c) for a,c in v.items()}
    print(k,str(v)[:200])

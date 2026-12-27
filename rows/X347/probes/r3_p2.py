import sys; sys.path.insert(0,"/tmp/rev347")
from e import *
import e as _e
_o=_e.LTMLE
def _L(*a,**k): return _o(*a,**k)
def mk(regs,ref,hz,**k): return _o(regs,reference=ref,horizons=list(hz),simultaneous=False,random_state=0,outcome_learner=LR(),treatment_learner=LR(),survival_model="hazard",**k)
import cleverly.longitudinal.hazard_backward as hb
W=np.where
g=np.random.default_rng(0); n=1000; w=g.integers(0,2,n); a=g.integers(0,2,n); f=a==w; L=(g.random(n)<.5).astype(float)
c=panel(g,n,[W(f,0,.2),W(f,.15,.2)])
d=pd.DataFrame(dict(W=w,A=a,L=L,Y1=(c[:,0]>0).astype(int),Y2=(c[:,1]>0).astype(int))); d.loc[d.Y1==1,"L"]=np.nan
os.environ["X347"]="off"
one=hb.backward_pass
def twice(*x,**k): one(*x,**k); return one(*x,**k)
for name,fn in (("second pass",twice),):
  for keep in (True,):
    hb.backward_pass=fn
    for cf in (1,2):
      try:
        r=mk({"rule":rule,"ctl":0},"ctl",[1,2],step_size=.02,targeting="one_step",pseudo_learner=LinearRegression(),node_bounds={1:(.002,.5)},keep_learners=keep,n_folds=cf).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],time_varying=[[],["L"]])
        print(name,"keep",keep,"cf",cf,"ok",[(k,round(e.psi,5),e.inference) for k,e in r.estimates.items()][:2])
      except Exception as e: print(name,"keep",keep,"cf",cf,type(e).__name__,str(e)[:300])

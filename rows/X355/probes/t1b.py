"""Ratio trim that binds: U before the trim against the move."""
from base import *; from tr import *
from cleverly.longitudinal import SDR
for s in range(3):
  for thr in (None,.95):
   for cls,ps in ((LTMLE,LinearRegression()),(LTMLE,Sat()),(SDR,Sat())):
    if thr is None and s: continue
    E=[]
    def q(h): p=np.where(np.asarray(h["A1"])==0,QL*np.asarray(h["W"]),.5); return np.c_[1-p,p]
    QL=.4; rg=DynamicRegimen("x",(mk(.5,.3,.8).plan[0],Stochastic(q,"b",density_kind="known")))
    for D in (0.,.1):
      kw={} if thr is None else dict(ratio_trim=thr)
      try: r=cls({"x":rg},horizons=[2],outcome_learner=Bump(D),treatment_learner=SatC(),pseudo_learner=ps,n_folds=1,random_state=0,simultaneous=False,**kw).fit(law(s,2000,.98),outcome=["Y1","Y2"],treatment=["A1","A2"],baseline=["W"])
      except Exception as x: print(cls.__name__,type(x).__name__,str(x)[:120]); break
      e=next(iter(r.estimates.values())); E.append(e.psi)
      if D==0: U,B_=z.read(r)[0][3:]; old.CAP.update(z.CAP); Uo,Bo=old.read(r)[0][3:]; inf=e.inference
    else: print("seed",s,"trim",thr,cls.__name__,type(ps).__name__,"U",round(U,5),"B",round(B_,2),"rev6 U",round(Uo,5),"B",round(Bo,2),"move",round((E[1]-E[0])/.1,5),inf)

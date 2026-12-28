from d2 import *
d=law(2,2000,H)
for tn,tl in (("const",DummyClassifier()),("logit",lr())):
    compare(f"3 tilts wt 5 folds {tn}",d,T(2.,.5,(1,4,2)),tl,nc,n_folds=5,**A)
    c.SAT=False; compare(f"3 tilts wt main-effect regressions {tn}",d,T(2.,.5,(1,4,2)),tl,nc,**A); c.SAT=True
# bounds: known policy at visit 1, tilt at the last
q1=Stochastic(lambda h:np.tile([.5,.5],(len(h),1)),"half",density_kind="known")
H2=[(0,1,2)]
for wt in (False,True):
  d=law(3,3000,H2,wt=wt,rare=.03)
  for tn,tl in (("const",DummyClassifier()),("logit",lr())):
    for gb in ("auto",.1,.2):
      for od in ((1.,(1,1,1)),(2.,(1,4,2))):
        compare(f"policy,tilt,tilt wt={wt} {tn} g_bounds={gb} {od}",d,DynamicRegimen("q",(q1,Incremental(od[0]),F(*od[1]))),tl,nc,g_bounds=gb,**A)

exec(open('scratch/bias.py').read().split('for scale')[0])
from sklearn.dummy import DummyClassifier
def cells(x):
 u,w,t=np.asarray(x).T
 return np.column_stack([1-2*t,2*t*u,2*t*(1-u)])
s=s*.5
g=.5+1e-15-.5
z=s+2*s*g+g*5.55e-13*b
y=.5+(2*a-1)*(.5*s+.15*b)+(2*r-1)*np.where(s,1e-14,.05)
d=d.assign(Y=y,S=s,Z=z)
for direct in (False,True):
 with pytest.MonkeyPatch.context() as m:
  if direct:
   f=ec._difference_columns
   m.setattr(ec,'_difference_columns',lambda x:np.column_stack([f(x),b]))
  try:
   q=assess(d,cross_fit=True,n_folds=10,q_bounds=(0.,1.),
    treatment_learner=DummyClassifier(strategy='uniform'),
    outcome_learner=make_pipeline(FunctionTransformer(cells),LinearRegression(fit_intercept=False)))
   p=q[key];print(q.status,q.span,p.psi,p.plugin_std_error,p.supplies_inference,p.std_error)
  except Exception as e:print(type(e).__name__,str(e)[:180])

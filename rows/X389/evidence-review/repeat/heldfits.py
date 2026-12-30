from pathlib import Path
exec(Path('plans/rows/X389/evidence-review/change/panel.py').read_text().split('def check')[0])
from cleverly.estimators.serialize import dumps,loads
from dataclasses import fields,replace
import pickle,joblib
from sklearn.linear_model import LinearRegression,LogisticRegression
for i,(cause,known,plan,m) in enumerate([(False,None,(1,1,1),'tmle'),(True,k,(0,0,0),'ipw'),(False,None,tilt,'parametric_gformula'),(True,k,1,'parametric_gformula'),(False,k,0,'gcomp')]):
 with warnings.catch_warnings(record=True) as log:
  warnings.simplefilter('always')
  d=c.TimeToEvent('t','e' if cause else 'event','a',('u',),causes={1:'a',2:'b'} if cause else None,treatment_probabilities=known)
  opts=dict(random_state=71)
  if m=='tmle':opts.update(n_folds=2,outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression())
  if m=='gcomp':opts.update(outcome_learner=LinearRegression(),pseudo_learner=LinearRegression())

  try:
   e=c.CausalStudy(f,design=d).identify(c.RegimeMean({'x':plan}))
   assert next(x.available for x in e.available_methods() if x.name==m)
   e.planned_fits(method=m,**opts)
   v=e.estimate(method=m,**opts)
  except Exception as ex:print(i,type(ex).__name__,str(ex)[:130]);continue
 w=[(x.category.__name__,str(x.message)) for x in log]
 path=Path('scratch')/('held'+str(i)+'.bin')
 if sys.argv[1]=='base':
  path.write_bytes(pickle.dumps((dumps(v),w)))
  print(i,'ok')
 elif path.exists():
  blob,old=pickle.loads(path.read_bytes())
  a,b=loads(blob),loads(dumps(v))
  b=replace(b,provenance=replace(b.provenance,created_utc=a.provenance.created_utc))
  print(i,'warnings',w==old,'diff',[x.name for x in fields(b) if joblib.hash(getattr(a,x.name))!=joblib.hash(getattr(b,x.name))])


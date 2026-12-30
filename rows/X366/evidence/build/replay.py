from pathlib import Path
import sys,runpy,warnings
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
row=Path(__file__).resolve().parents[2]
review=row/'evidence-review'
sys.path.insert(0,str(review))
# Run the missing-outcome example with the other targeting scheme.
source=(review/'missing.py').read_text()
exec(source.replace('targeting_scheme="fold"', 'targeting_scheme="pooled"').replace('b.fluctuations["mean"].folds[0].converged','b.estimates["ate"].std_error'))
from cleverly.estimators.serialize import dumps,loads
import numpy as np
from tests.unit.test_projection_fold_rank import FOLDS,frame
z=frame([1]).assign(wt=0.)
z.loc[[6,12,62,76,88,94,96,182,197,215,243,258],'wt']=1.
model=TMLE(n_folds=10,random_state=0,cv_evaluation=True,estimands=('ey_obs',),
           n_bootstrap=30,n_jobs=1,simultaneous=False,g_bounds=(.05,.95),q_bounds=(0.,20.),
           outcome_learner=LinearRegression(),treatment_learner=DummyClassifier())
b=model.fit(z,outcome='Y',treatment='A',covariates=['V','W'],weights='wt').single()
for result in (b,loads(dumps(b))):
    summary=result.contrast(lambda p:p[0],['ey_obs']).bootstrap
    print(type(result.bootstrap).__name__,getattr(result.bootstrap,'n_weightless','absent'),
          type(summary).__name__,getattr(summary,'n_weightless','absent'),summary.withheld_reason)
sys.path.insert(0,str(review/'repeat'))
sys.argv=['routes.py',Path.cwd().name]
runpy.run_path(str(review/'repeat'/'routes.py'),run_name='__main__')

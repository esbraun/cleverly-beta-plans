import warnings
warnings.filterwarnings('ignore')
from tests.unit.test_few_folds import _fit,TMLE
from cleverly._support_rows import POINT_ROWS
r=next(r for r in POINT_ROWS if r.id=='T04')
print(r.key.options,r.limits)
for k in [2,3,4,5]:
 f=_fit(TMLE,n_folds=k,targeting_scheme='fold',cv_evaluation=True)
 e=f['ate']
 print(k,e.support.label,e.support.reason[:150],e.support.limits)
 print('companion',f.cv_targeting.pooled['ate'].ci)

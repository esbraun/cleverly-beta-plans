"""Compare default and registered controls; run in tmle after controls.py."""
import sys
sys.argv[1:]=['replay']
from controls import default,F,P,g,digest,warnings,np,patch,DRTMLE,orig,count,SuperLearner
from cleverly.estimators import drtmle
from cleverly import _support as S
from pathlib import Path
ev=Path(__file__).parent
expected={l.split()[0]:l.split()[-2] for l in (ev/'base.txt').read_text().splitlines()}
# Show a real removal of the foldwise exemption on each already-fitted request.
# The resulting support or guard must disagree before there can be any solve.
from tests.unit.test_drtmle_flexible import data
for kn in (True,False):
 s=DRTMLE(estimands=('ate',),random_state=0)
 d=data(kn)
 def check():
    x=S.support_for(S.classify(s,d,('ate',)),'influence_curve',estimand='ate')
    assert s.guard_in_force(d)==('Q','g')
    assert x.label==('experimental' if kn else 'supported')
 check()
 with patch.object(drtmle,'_uses_foldwise',return_value=False):
    try:check()
    except AssertionError:print('default failed without exemption',kn)
    else:raise AssertionError
 check()
np.random.seed(361)
with warnings.catch_warnings(record=True) as w,patch.object(SuperLearner,'fit',count):
 import controls
 controls.calls=0
 warnings.simplefilter('always')
 a=default(True,True)
x=a.extra['drtmle']
h=digest((a.nuisance,a.fluctuations,a.estimates,x,[(m.category.__name__,str(m.message)) for m in w]))
print('declared default repeat',controls.calls,h)
assert h==expected['default-True-True']

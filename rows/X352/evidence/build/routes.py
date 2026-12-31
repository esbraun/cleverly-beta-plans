"""Check the records that actually reach public contrasts, including repeat and tilt paths."""
import warnings
from pathlib import Path
import cleverly
assert Path(cleverly.__file__).is_relative_to(Path.cwd()/'src')
from tests.unit.test_measured_targets import _fit
from tests.unit.test_missingness_tilt_targeted import _fit as missing, _tilt_targets
from cleverly.sensitivity.missingness import _targeted_tilt
from tests.unit.test_mediation_incremental import _cached
from tests.unit.test_policy_ratio_interval import _paf
warnings.simplefilter("ignore")
for row in ('G31.survival','G63.held.mtp','G63.multinode.in_sample','G49.in_sample','incremental'):
    f=_cached("with_z") if row=='incremental' else _fit(row)
    keys=[k for k,e in f.estimates.items() if e.scale=='level' and e._record]
    print(row,keys[:8])
    for x,y in [(x,y) for i,x in enumerate(keys) for y in keys[i+1:] if f[x]._record.shared(f[y]._record)][:5]:
        try:
            e=f.ratio(x,y)
            print(x,y,e.interval_scale,e._added,e.support.label)
        except Exception as exc:print(str(exc)[:170])
for repeated,fold in [(1,False),(1,True),(3,False)]:
    try:
        f=missing(cross_fit=True,repeats=repeated,cv_evaluation=fold,estimands=('ey0','ey_obs','par','paf'))
        e=f['par']
        print(repeated,fold,e.interval_scale,e._added,e._contrast)
        for gamma in (0.,1.,2.):
            q=_targeted_tilt(f,list(_tilt_targets(f).values()),gamma,dict.fromkeys(f.data.arm_codes,1.))['par']
            print(gamma,q._withheld_tilt,q._contrast,q.std_error,e.std_error)
    except Exception as exc:print(type(exc),str(exc)[:250])
print([(k,v._added) for k,v in _paf().estimates.items()])


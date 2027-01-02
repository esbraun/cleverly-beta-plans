"""Read the quantities compared by the stratified continuity test."""
import inspect
from tests.unit import test_missingness_tilt_targeted as t
f=t.test_a_stratified_tilt_reaches_the_fits_curve_as_gamma_vanishes
code=inspect.getsource(f).split("    for name in marginal:")[0]
exec(code+'''    for name in marginal:
        a,b=result[name],near[name]
        print(name,a.std_error,a._pre_mar_std_error(),b.std_error,a._added,b._added,np.max(abs(a.influence_curve-b.influence_curve)))
''',vars(t))
getattr(t,f.__name__)()

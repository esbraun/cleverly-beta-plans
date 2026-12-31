from pathlib import Path
import sys, cleverly, warnings
t = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (t/'src/cleverly/__init__.py').resolve()
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.replace('from cleverly._support import POLICY_TIE',
    'POLICY_TIE="absent!"' if t.name=='base' else 'from cleverly._support import POLICY_TIE'))
warnings.simplefilter("ignore")
print(t.name)
if t.name=='base':
    estimator_module._SequentialEstimator._held_policies = None
for method in ('test_threads_give_the_serial_fit','test_a_study_gives_the_fit_of_the_estimator'):
    getattr(TestAFittedPolicy(),method)()
    print(method,"PASS")
m = record_of(fitted_policy_fit(scripted_regimens())).covariance
print(len(m.failures), np.isfinite(m.leave_one_out).sum(), m.leave_one_out.size)
import runpy,traceback
for check in ["strong","splits"]:
    try: runpy.run_path(f"scratch/{check}.py")
    except Exception: traceback.print_exc()

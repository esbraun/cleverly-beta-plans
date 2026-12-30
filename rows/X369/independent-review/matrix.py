from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
normal=cluster_jackknife.jackknife_covariance
def wrong(x):
    return 4*normal(x)
jackknife_covariance=cluster_jackknife.jackknife_covariance=wrong
def fresh(refits):
    return scripted_regimens(refits=refits or tree.name=="base")
r=assert_held(fresh)
m=record_of(r).covariance
v=m.leave_one_out[:,0]
print("assert_held passed",len(m.failures),round(float(m.matrix[0,0]),7),
      round(float((len(v)-1)*v.var()),7))

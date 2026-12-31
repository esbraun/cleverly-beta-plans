from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
import textwrap
body=src.split("def test_each_route_keeps_the_policies(self, route: str) -> None:")[1].split("        result = assert_held")[0]
def probe(route):
    local={"route":route}
    exec(textwrap.dedent(body),globals(),local)
    made=local["made"]
    settings=dict(columns=local["columns"],frame=local["frame"],**local["settings"])
    r=assert_held(made,**settings)
    c=record_of(r).covariance
    assert np.isfinite(c.leave_one_out).all()
    independent=np.cov(c.leave_one_out.T,ddof=0)*(len(c.clusters)-1)
    np.testing.assert_allclose(c.matrix,independent,rtol=1e-10,atol=1e-15)
    print(route,c.leave_one_out.shape,len(c.failures),sum(POLICY_TIE in x.support.reason for x in r.estimates.values()))
for route in ["weights","held decision","vector","repeated","survival","competing"]:
    try: probe(route)
    except Exception as ex: print(route,type(ex).__name__,str(ex)[:200])
import runpy,traceback
try: runpy.run_path("scratch/pool.py")
except Exception: traceback.print_exc()

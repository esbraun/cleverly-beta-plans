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
from functools import partial
body=src.split("def test_each_route_keeps_the_policies(self, route: str) -> None:")[1].split("        result = assert_held")[0]
for key in ("T1","T2","T4","weights","survival","competing","repeated","held decision","vector"):
    if key=="T1": made,kw=scripted_regimens,{}
    elif key=="T2": made,kw=partial(scripted_regimens,{**SCRIPT,"fixed":(1,2)}),dict(reference="fixed")
    elif key=="T4": made,kw=partial(scripted_regimens,{"p":((1,)*5,(2,)*5),"fixed":(1,2)}),{}
    else:
        d={"route":key}
        exec(textwrap.dedent(body),globals(),d)
        made,kw=d["made"],dict(columns=d["columns"],frame=d["frame"],**d["settings"])
    x=fitted_policy_fit(made(refits=False),**kw)
    m=record_of(x).covariance
    print(key,len(m.failures),np.isnan(m.leave_one_out).all(),np.array_equal(m.leave_one_out,m.leave_one_out))
if tree.name=="mutant":
    from tests.unit.test_cluster_jackknife_fitted import TestAFittedPolicy
    try: TestAFittedPolicy().test_a_study_gives_the_fit_of_the_estimator()
    except AssertionError: print("wrapper detected failure")
    else: print("unexpected wrapper pass")

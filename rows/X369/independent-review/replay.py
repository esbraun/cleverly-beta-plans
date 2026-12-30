from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
for lower, other in [(.25,.01),(.01,.25)]:
    r=fitted_policy_fit(scripted_regimens({"p":(1,(1,0,2,1,0))}),g_bounds=(lower,1.),
                        cluster_variance="influence_curve")
    mod=estimator_module
    curve=mod.longitudinal_truncation_curve(r,[lower,other])
    replay=mod._refit_bound(r,r.repeats[0],(other,1.))
    for z in [r,replay]:
        x=next(iter(z.estimates.values()))
        print(lower,x.inference,x.supplies_inference,x.support.reason.count(POLICY_TIE))

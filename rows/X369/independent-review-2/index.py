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
body=src.split("class TestAFittedPolicy:")[1].split("class TestTheLimitNearATie:")[0]
code=body.split("# Two arms at each visit")[1].split("        by_hand =")[0].split("\n",1)[1]
exec(textwrap.dedent(code))
by=refits_by_hand(lambda: scripted_regimens(script,refits=True))
for mutant in ("none","first fold","folds","visits","regimens"):
    orig=estimator_module.resolve_tuned_plans
    def wrong(regimens,data,folds,held=None):
        if held is not None:
            held={"none":held,"first fold":[(p[0],)*5 for p in held],
                  "folds":[p[::-1] for p in held],
                  "visits":[tuple(x[::-1] for x in p) for p in held],
                  "regimens":held[::-1]}[mutant]
        return orig(regimens,data,folds,held)
    estimator_module.resolve_tuned_plans=wrong
    r=fitted_policy_fit(scripted_regimens(script))
    print(mutant,len(record_of(r).failures),same_refits(r,by))
    estimator_module.resolve_tuned_plans=orig
import runpy,traceback
for num in [100,200,60]:
    print(num)
    try: runpy.run_path(f"scratch/pool{num}.py")
    except Exception: traceback.print_exc()

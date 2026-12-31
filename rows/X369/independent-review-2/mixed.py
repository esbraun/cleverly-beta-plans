from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
from cleverly.longitudinal import SDR
for engine,jk in [(LTMLE,False),(LTMLE,True),(SDR,True)]:
    frame=fitted_frame().assign(D=np.random.default_rng(4).normal(size=300))
    def step(f):
        return JointPolicy("up",{"V1":to_arm(1),"D":Shift(.2,cap=None)},policy_kind="known")
    reg=[DynamicRegimen("p",(to_arm(1),FittedPolicy("p",fit=step,target="fold_average")))]
    try:
        opts={"cluster_variance":"jackknife"} if jk else {}
        est=engine(reg,**CONTINUOUS,**opts,treatment_learner=LogisticRegression(),
                   n_folds=5,random_state=0,simultaneous=False)
        r=est.fit(frame,**(FITTED_COLUMNS|dict(treatment=["A1",["V1","D"]],continuous_treatment=["D"])))
        x=next(iter(r.estimates.values()))
        print(engine.__name__,jk,x.supplies_inference,x.support.reason.count(POLICY_TIE))
    except Exception as ex:
        print(engine.__name__,jk,type(ex).__name__,"continuous treatment" in str(ex))
import runpy,traceback
try:
    runpy.run_path("scratch/splits.py")
except Exception:
    traceback.print_exc()
try:
    runpy.run_path("scratch/crossing.py")
except Exception:
    traceback.print_exc()

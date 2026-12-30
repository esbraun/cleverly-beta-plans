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
for engine in (LTMLE, SDR):
 for arm in (0,1):
    frame = fitted_frame(60)
    frame = frame.assign(A2=frame.A2.where(frame.E1==0))
    nodes = scripted_regimens({'p':(1,(arm,)*5),'a':(0,0)})
    r = engine(nodes, reference='a', n_folds=5, random_state=0, simultaneous=False,
        restricted_horizons=[2], outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(), pseudo_learner=LinearRegression()
        ).fit(frame, **(FITTED_COLUMNS | {'outcome':['E1','E2']}))
    risks = [[n for n in r.estimates if n.startswith("risk_") and n.endswith(f"t={t}]")]
             for t in (1,2)]
    items = [r[x[0]] for x in risks] + [r.ratio(*risks[0]), r.rmst("p, fold average",2)]
    print(engine.__name__, arm, [round(float(x.psi),6) for x in items],
          [x.support.reason.count(POLICY_TIE) for x in items])
import runpy, traceback
try:
    runpy.run_path("scratch/iso.py")
except Exception:
    traceback.print_exc()

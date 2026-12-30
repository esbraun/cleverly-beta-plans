import cleverly,sys,warnings,importlib.util
from pathlib import Path
root=Path.cwd()
tree=sys.argv[1]
module=Path(cleverly.__file__).resolve().relative_to(root)
assert module==Path(tree+"/src/cleverly/__init__.py")
print(module.as_posix())
spec=importlib.util.spec_from_file_location("checks","tmle/tests/unit/test_drtmle_projection_once.py")
t=importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)
from cleverly.sensitivity import simulated_confounding,ConfounderStrengthGrid,omitted_variable_bounds
warnings.simplefilter("ignore")
f=t.sample()
r=t.build(f)
name="cate_projection[W]"
for label,call in [
    ("simulated",lambda: simulated_confounding(r,estimand=name,grid=ConfounderStrengthGrid(treatment=(0.,.1),outcome=(0.,.2)),random_state=5)),
    ("jackknife",lambda: t.build(f.assign(unit=f.index//25),inputs={"id":"unit"},cluster_variance="jackknife",cross_fit=True,n_folds=3,reduced_outcome_learner=t.LinearRegression())),
    ("omitted",lambda: omitted_variable_bounds(r,estimand=name,cf_y=0.,cf_d=0.,assume_consistent_mechanism=True))]:
    try:
        print(label,type(call()).__name__)
    except t.CapabilityError as e:
        print(label,type(e).__name__,str(e)[:170])
if tree=="tmle":
    f=t.sample(n=500)
    f.loc[0,"V"]=30.
    fit=t.fluct(t.build(f,cross_fit=True,n_folds=3,reduced_outcome_learner=t.LinearRegression()))
    print("floor",fit.outcome_floor.lower,fit.outcome_floor.upper)
    for x in fit.carried:
        print("range",x.observed.min(),x.observed.max())

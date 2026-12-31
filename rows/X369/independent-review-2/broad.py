from pathlib import Path
import sys, cleverly
tree = Path(sys.argv[1])
assert Path(cleverly.__file__).resolve() == (tree/'src/cleverly/__init__.py').resolve()
print(tree.name, flush=True)
src = Path('tmle/tests/unit/test_cluster_jackknife_fitted.py').read_text()
exec(src.split('class TestAFittedPolicy')[0].replace('from cleverly._support import POLICY_TIE',
    'from cleverly._support import POLICY_TIE' if tree.name != 'base' else 'POLICY_TIE="absent!"'))
warnings.simplefilter('ignore')
from cleverly.validation.refute import refute
from cleverly.interventions import DoseQuantile
from dataclasses import replace
def describe(r):
    for n,x in r.estimates.items():
        print(n,x.psi,x.std_error,x.interval,x.inference,x.support.label)
def attempt(func):
    try: func()
    except Exception as ex: print(type(ex).__name__,str(ex)[:180])
for mode in ("static","fixed","fit","repeats","keep"):
    def check():
        print(mode)
        opts = {}
        script = {"a":(1,2),"b":(0,0)}
        if mode in ("fit","fixed","keep"):
            script = {"p":(1,(2,)*5 if mode=="fixed" else (1,0,2,1,0))}
        if mode in ("fit","repeats"): opts["cluster_variance"]="influence_curve"
        if mode=="repeats": opts["repeats"]=2
        if mode=="keep": opts.update(keep_learners=True,n_jobs=2)
        r=fitted_policy_fit(scripted_regimens(script,refits=True), **opts)
        describe(r)
        if mode=="keep": print(r.fitted_learners is not None, getattr(r.estimator,"_held_policies",None))
        if mode=="repeats":
            rr=refute(r,estimand=next(iter(r.estimates)),tests=("random_common_cause",),n_replicates=3,random_state=44)
            print(type(rr).__name__)
    attempt(check)
def caps():
    node=scripted([to_arm(1)]*5)[0]
    f=fitted_frame().assign(D=np.random.default_rng(17).normal(size=300))
    reg=DynamicRegimen("p",(node,Shift(.2,cap=DoseQuantile(.5),target="fold_average")))
    cols=FITTED_COLUMNS|dict(treatment=["A1","D"], continuous_treatment=["D"])
    r=fitted_policy_fit([reg],columns=cols,frame=f,cluster_variance="influence_curve")
    describe(r)
    print("cap note",POLICY_TIE in next(iter(r.estimates.values())).support.reason)
    attempt(lambda: fitted_policy_fit([reg],columns=cols,frame=f))
    attempt(lambda: r.estimator.refit(r.data,frozen_seeds=(7,9)))
attempt(caps)
for trim in (None,.8):
    def replay():
        r=fitted_policy_fit(scripted_regimens({"p":(1,(1,0,2,1,0))}),ratio_trim=trim,cluster_variance="influence_curve")
        draw=r.repeats[0]
        mod=estimator_module
        print(mod.longitudinal_truncation_curve(r,[None,.8]))
        mech=replace(draw.mechanism,ratio_trims={})
        if trim is None: mech=replace(mech,ratio_trims=mod._quantile_trims(r,draw,mech,.8))
        new=mod._refit_bound(r,replace(draw,mechanism=mech),r.config.g_bounds)
        for z in [r,new]:
            x=next(iter(z.estimates.values()))
            print(trim,x.inference,x.supplies_inference,x.support.reason.count(POLICY_TIE))
    attempt(replay)
import runpy,traceback
for num in ["binary","medium","big"]:
    print(num)
    try: runpy.run_path(f"scratch/{num}.py")
    except Exception: traceback.print_exc()

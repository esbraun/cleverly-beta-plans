from pathlib import Path
import sys, inspect, textwrap, warnings, pytest
import cleverly, cleverly.study as S, cleverly.longitudinal.estimator as E
assert Path(cleverly.__file__).parents[2].name == "head"
warnings.simplefilter("ignore")
import tests.unit.test_causal_study as A
import tests.unit.test_longitudinal_truncation_refit as B
assert Path(A.__file__).parents[2].name=="head"
I=S.IdentifiedEffect
def edit(p,owner,name,old,new):
    fn=getattr(owner,name)
    code=textwrap.dedent(inspect.getsource(fn))
    assert old in code,old
    ns={}
    exec("from __future__ import annotations\n"+code.replace(old,new),vars(inspect.getmodule(fn)),ns)
    p.setattr(owner,name,ns[name])
def check(test,*args):
    try: test(*args)
    except (Exception,pytest.fail.Exception) as ex: print(test.__name__,args[:1],type(ex).__name__,str(ex)[:85])
    else: print(test.__name__,args[:1],"pass")
restricted=A.test_restricted_means_leave_ipsi_out
markov=A.test_a_markov_order_leaves_the_parametric_gformula_out
med=A.test_mediation_scale_settings
known=A.test_a_known_baseline_treatment_is_tilted_over_a_time_grid
levels=B.test_the_levels_in_a_restricted_difference_follow_their_own_report
for mutate in (False,True):
    print("mutate",mutate)
    with pytest.MonkeyPatch.context() as p:
        if mutate:
            edit(p,I,"_point_settings",'in {"learned_rule", "mediation"}','== "learned_rule"')
            edit(p,I,"_listed_methods","if ipsi:","if False:")
            edit(p,I,"_gformula_method",'if getattr(data, "markov_order", None) is not None:',"if False:")
            edit(p,S,"_tilts_declared","if not data.is_held_node(time)","")
        check(restricted,True)
        check(restricted,False)
        check(markov)
        check(med,"score")
        check(med,"Y1")
        check(known)
for mode in ("full","copy","restore","rows","lookup","main"):
    print(mode)
    with pytest.MonkeyPatch.context() as p:
        if mode=="copy": edit(p,E._SequentialEstimator,"_with_restricted","for name in built:","for name in ():")
        if mode=="restore": edit(p,E._SequentialEstimator,"_with_restricted","components[name, index] = original","pass")
        if mode=="rows": edit(p,E,"_refit_bound","(estimate, *(estimate.components or ()))","(estimate,)")
        if mode=="lookup": edit(p,E,"_with_support_of","truncation[source.support.row]","truncation[fitted.support.row]")
        if mode=="main": edit(p,E._SequentialEstimator,"_with_restricted","estimates = {**result.estimates, **built}","estimates = {**result.estimates, **{n: replace(v,components=None) for n,v in built.items()}}")
        for rep in (1,2): check(levels,rep,p)

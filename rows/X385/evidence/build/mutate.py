"""Run from tmle. Mutate one loaded function at a time, restoring it on every path."""
import inspect, textwrap, warnings, sys
from importlib import import_module
from unittest.mock import patch
from pathlib import Path
import pytest
import cleverly
from tests.unit import test_constant_level as t
from cleverly.longitudinal import estimator as E, sequential as S
from cleverly import _model_scope as M
from cleverly.estimators import TMLE
T=import_module("cleverly.estimators.tmle")
I=import_module("cleverly.estimators.iptw")
assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd()/"src")
print("tmle/src/cleverly/__init__.py")
warnings.simplefilter("ignore")
failures=[]
def run(case,mod,name,old,new,test,*args):
    if name=='constant_levels' and test not in [t.test_hidden_outcomes,t.test_scored]:mod=E
    original=getattr(mod,name)
    src=textwrap.dedent(inspect.getsource(original))
    assert old in src,(name,old)
    d={}
    exec("from __future__ import annotations\n"+src.replace(old,new),inspect.unwrap(original).__globals__,d)
    with patch.object(mod,name,d[name]):
        try:test(*args)
        except AssertionError:
            print("FAIL as required",case,test.__name__,*(a for a in args if not isinstance(a,pytest.MonkeyPatch)),flush=True)
        except Exception as exc:
            print("ERROR",case,type(exc).__name__,str(exc)[:120],flush=True)
            failures.append(case)
        else:
            print("SURVIVED",case,flush=True)
            failures.append(case)
    assert getattr(mod,name) is original
def exact():
    d=t.panel(.3)
    d.loc[d.index[(d.A==1)&(d.W==1)][0],"Y"]=.1+.2
    assert "ey_regimen[r]" in t.held(t.fit(d))
for binary in [False,True]:
    run("T1 whole only",E,"_parameter_status","fit._level_hits or ","",t.test_rule,0,binary)
for term in [" & step.trained_on"," & (step.clever != 0)"," & (data.weights > 0)"]:
    run("T2 omit"+term,S,"scored_rows",term,"",t.test_scored if "step" in term else t.test_hidden_outcomes)
run("T2 observed",S,"scored_rows","data.uncensored_through(h)","np.ones(len(data.weights),bool)",t.test_hidden_outcomes)
run("T2 singleton",S,"constant_levels","if one_value(values, scale)","if len(values)>1 and one_value(values, scale)",t.test_scored)
run("T2 exact",S,"constant_levels","if one_value(values, scale)","if np.ptp(values)==0",exact)
run("T2 all scale",S,"constant_levels","np.abs(outcome[rows])","np.abs(outcome)",t.test_hidden_outcomes)
for engine in [t.LTMLE,t.SDR,t.IPSI]:
    run("T3 skip",E,"_with_levels","if hits:","if False:",t.test_routes,engine)
run("T3 clever",S,"scored_rows","if fit._stacked_rows is not None:","if False:",t.test_stacked,True)
for method in ["iterated","ipw","gcomp","hazard"]:
    run("T4 last only",S,"constant_levels","range(1, h + 1)","[h]",t.test_early_visit,method)
run("T4 all causes",S,"constant_levels","event_by(h, fit.cause)","event_by(h)",t.test_causes,"hazard",False)
run("T5 projection",E,"_project_fits","if hits:","if False:",t.test_isotonic_middle)
for point in (True,False):
    for test,name in [(t.test_cluster_refits,"_jackknife"),(t.test_design_refits,"_replicate_refit")]:
        with pytest.MonkeyPatch.context() as mp:
            run("T6 check refits",TMLE if point else E._SequentialEstimator,name,"refitter._check_levels = False","refitter._check_levels = True",test,point,*([mp] if name=="_replicate_refit" else []))
run("T7 declaration",E,"_observed_course","maps is None or not _identity_maps(maps, rows)","True",t.test_course,0,False)
run("T7 scored moves",T,"_arms_read_by_code","if outcome is not None and policies.component_codes is not None:","if False:",t.test_course,1,True)
run("T7 dose",E,"_observed_course",'if not _identity_joint(', 'if False and not _identity_joint(',t.test_mixed,.1)
for engine in [t.LTMLE,t.SDR,t.IPSI]:
    run("T9a skip",E,"_msm_estimates","if checked:","if False:",t.test_projection,engine,False)
run("T9a shared",E,"_msm_estimates","loaded[:, cell, column]","loaded[:,cell,:].any(axis=1)",t.test_projection,t.LTMLE,True)
for case in t.cost+t.events:
    run("T9bc pooled",E,"_msm_estimates","[None, *np.unique(blocks[rows])]","[None]",t.check_case,case,int(case in t.cost))
run("T9b exact",M,"_row_support","<= tol *","<= 0 *",t.test_recoding)
run("T9b zero weight",M,"_row_support","(weights[:, None] > 0)","True",t.test_link_and_masses)
run("T9b zero mass",M,"_row_support","(mass > 0)","True",t.test_link_and_masses)
run("T9d fixed",M,"_row_support","100 * np.finfo(float).eps","0 * np.finfo(float).eps",t.test_bridge,True,1,.99)
run("T9d all support",M,"_row_support","support[live] = loaded","support[live] = True",t.test_link_and_masses)
with pytest.MonkeyPatch.context() as mp:
    run("T9d ignore failure",M,"_row_support","unresolved |= np.any(u != 0, axis=1)","pass",t.test_block_failure,0,mp)
run("T9e least squares",M,"_row_support","slope[live][rows]","np.ones(rows.sum())",t.test_link_and_masses)
run("T9e whole block",M,"_row_support","support[live] = loaded","support[live] = True",t.test_loaded_endpoints)
for form in [None,"targeted","one_step"]:
    for stochastic in [False,True]:
        run("T10 whole arm",T if form is None else I,"_arms_read_by_code","if outcome is not None and hits is not None:","if False:",t.test_point,form,stochastic)
run("T11 level first",S,"constant_levels","if one_value(outcome[rows], scale):","if False:",t.test_whole_node)
for collaborative in (True, False):
    with pytest.MonkeyPatch.context() as mp:
        run("T3 static forced",E,"_with_levels","if hits:","if not hits: hits=('forced',)\n        if hits:",t.test_static_survival,collaborative,mp)
run("T4 changed visits only",E,"_with_levels","if hits:","if hits and not plan.has_mtp:",t.test_natural_visit,True)
run("T4 wrong horizon",E,"constant_levels","data.outcome_at(h)","data.outcome_at(1)",t.test_repeated)
run("T5 drop block",E,"_project_fits","if hits:","if False:",t.test_real_projection_band)
run("T8 conflate nodes",S,"constant_nodes","if fit.hazard_clever is not None:", "if fit._level_hits: return (fit.horizon,)\n    if fit.hazard_clever is not None:",t.test_fold_separation)
run("T9e unrestricted",E,"_msm_estimates","loaded[:, cell, column]","groups[:,cell]>=0",t.test_unpooled_slope)
run("T9b unscaled",M,"_row_support","a /= np.max(np.abs(a), axis=0)","pass",t.test_bridge,False,1e6,1.01)
run("T1 binary only",E,"_parameter_status","fit._level_hits or ","(data.family=='binomial' and fit._level_hits) or ",t.test_rule,5,False)
run("T3 union",E,"_with_levels","if fit.simulation is not None or fit.at_risk_levels is not None:", "if fit.at_risk_levels is not None: out[key]=replace(fit,_level_hits=('union',))\n        if fit.simulation is not None or fit.at_risk_levels is not None:",t.test_separable)
run("T3 Riesz",E,"_with_levels","if hits:","if False:",t.test_riesz)
run("T3 policy weighted",E,"_with_levels","if hits:","if False:",t.test_weighted_policy)
R=import_module("cleverly.inference.results")
def derived():
    result=t.fit(t.panel())
    assert not result.contrast(lambda x:100*x[0],["ey_regimen[r]"]).supplies_inference
run("T5 inherit",R,"inference_status","return precedent_status(statuses)","return 'influence_curve'",derived)
with pytest.MonkeyPatch.context() as mp:
    run("T6 reduced covariance",E._SequentialEstimator,"_replicate_refit","if not columns else estimates | columns","if True else estimates | columns",t.test_design_refits,False,mp)
    run("T9d weighted",M,"_row_support","a /= np.max","a *= weights[:,None]\n            a /= np.max",t.test_partition_weights,mp)
with pytest.MonkeyPatch.context() as mp:
    run("T9d curvature",M,"_row_support","if columns.sum() == 1:","if False:",t.test_block_failure,0,mp)
run("T9a all terms",E,"_msm_estimates","loaded[:, cell, column]","loaded.any(axis=(1,2))",t.test_projection,t.LTMLE,False)
run("T9c singleton",M,"_row_support","groups[live] = ","groups[live] = np.arange(live.sum()) # ",t.check_case,"line",0)
for case in ["mixed","scale","lines","lines3"]:
    run("T9b pooled lines",E,"_msm_estimates","[None, *np.unique(blocks[rows])]","[None]",t.test_separate_lines,case)
for case in ["one","later","joint","pooled"]:
    with pytest.MonkeyPatch.context() as mp:
        run("T3 skip",E,"_with_levels","if hits:","if False:",t.test_hazard_routes,case,mp)
run("T3 joint",E,"_with_levels","if hits:","if False:",t.test_joint_treatment)
run("T3 removed",E,"_with_levels","if hits:","if False:",t.test_removed_cause,"hazard")
run("T10 learned",T,"_arms_read_by_code","if outcome is not None and hits is not None:","if False:",t.test_learned)
run("T11 earlier",E,"_with_levels","if hits:","if hits and fit.horizon==1:",t.test_early_empty)
run("T9c pool early",E,"_msm_estimates","rows = loaded[:, cell, column]","rows = loaded[:, :, column].any(axis=1)",t.test_hazard_blocks,"indicators")
run("T9c ignore hazard",E,"_msm_estimates","if level_plans","if f.hazard_clever is None and level_plans",t.test_hazard_blocks,"partial")
run("T9c earlier event",S,"scored_rows","rows &= data.event_free_through(h - 1)","rows &= data.event_free_through(h)",t.test_hazard_blocks,"saturated")
print("unexpected",failures)
sys.exit(bool(failures))

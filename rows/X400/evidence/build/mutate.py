"""Isolate each mutation in one patch context. Use the actual T3 assertions."""
import inspect, textwrap, warnings
from unittest.mock import patch
from pathlib import Path
import pytest
from cleverly.estimators import _estimand_kinds as kinds, _arm_leverage as leverage, _tuned_policies as tuned
from cleverly.estimators import mediation, TMLE, AdaptiveIPTW
from cleverly.longitudinal import structural, blip
from cleverly.survival import engine, longitudinal
from cleverly.sensitivity import omitted_variable as omitted
from tests.unit import test_parameter_owners as t, test_point_tuned_caps as p
warnings.simplefilter("ignore")
failed=[]
def check(label,mutation,test,*args):
    try:
        with mutation:
            test(*args)
    except (pytest.fail.Exception,AssertionError,RuntimeError,ValueError,KeyError) as err:
        print(label,test.__name__,type(err).__name__,str(err)[:145])
    else:
        failed.append(label)
        print(label,"SURVIVED")
def skip(module,name="_check_parameter_names"):
    return patch.object(module,name,lambda *args,**kw:None)
for labels in (("natural","down"),("down","natural"),("x","x|natural mediator"),("x|natural mediator","x")):
    check(str(labels),skip(mediation),t.test_incremental_blocks,labels)
check("static",skip(mediation),t.test_static_blocks)
check("structural",skip(structural,"_check_blip_names"),t.test_blip_nodes,structural.StructuralNestedMean)
check("projection",skip(blip),t.test_blip_nodes,blip.BlipProjection)
def no_terms(items):
    items=list(items)
    if items and items[0][0].startswith("reference:"): return
    kinds._check_parameter_names(items)
check("projection terms",patch.object(blip,"_check_parameter_names",no_terms),t.test_blip_nodes,blip.BlipProjection)
for cls in (AdaptiveIPTW,TMLE):
    check(cls.__name__,skip(kinds),t.test_stratum_aliases,cls)
    module=inspect.getmodule(cls)
    check(cls.__name__+" retarget",patch.object(module,"_check_point_names",lambda *args: kinds._check_point_names(*args) if len(args)==4 else None),t.test_stratum_aliases,cls)
    module=inspect.getmodule(TMLE)
    def no_bootstrap(*args):
        if inspect.currentframe().f_back.f_code.co_name != "_bootstrap_point_estimates":
            return kinds._check_point_names(*args)
    check(cls.__name__+" bootstrap",patch.object(module,"_check_point_names",no_bootstrap),t.test_stratum_aliases,cls)
for cause in ("b, c","b vs a, c"):
    check(cause,skip(engine,"_check_survival_names"),t.test_exact_time_rows,cause)
check("panel",skip(longitudinal,"_check_survival_names"),t.test_panel_rows)
if hasattr(t,"test_panel_contrasts"):
    check("panel contrast",skip(longitudinal,"_check_survival_names"),t.test_panel_contrasts)
sample=p.lawp.sample(1500,11)
# Outside the few-fold test module run its assertions at the shipped minimum.
src=textwrap.dedent(inspect.getsource(p.test_policy_component_names)).replace("n_folds=3","n_folds=5").replace("[fold 4]","[fold 6]")
ns=vars(p).copy()
exec(src,ns)
policy=ns["test_policy_component_names"]
for fitted in (True,False):
    for strata in (True,False):
        with skip(kinds):
            check(f"final {fitted=} {strata=}",skip(tuned),policy,sample,fitted,strata)
        def no_components(items):
            items=list(items)
            if any("[fold " in k and " fold " in v for k,v in items): return
            kinds._check_parameter_names(items)
        check(f"expanded {fitted=} {strata=}",patch.object(tuned,"_check_parameter_names",no_components),policy,sample,fitted,strata)
def old(module,fn):
    import ast
    path=Path("../base")/Path(module.__file__).relative_to(Path.cwd())
    source=path.read_text(encoding="utf8")
    node=next(n for n in ast.parse(source).body if getattr(n,"name",None)==fn)
    ns=vars(module).copy()
    exec("from __future__ import annotations\n"+ast.get_source_segment(source,node),ns)
    return ns[fn]
codes=old(kinds,"_codes_read")
check("all pairs",patch.object(kinds,"_codes_read",lambda name,data,objects,*args:codes(name,data,objects)),t.test_clustered_owners)
check("all counts",patch.object(leverage,"regime_counts",old(leverage,"regime_counts")),t.test_clustered_owners)
for test in (t.test_clustered_owners,t.test_level_and_contrast_kinds):
    check("split",patch.object(kinds,"point_estimand_kind",old(kinds,"point_estimand_kind")),test)
for flip in (True,False):
    check("both directions "+str(flip),patch.object(omitted,"axis_parameters",old(omitted,"axis_parameters")),t.test_learned_sides,flip)
# Isolate assembly backstops from the new preflight.
with skip(engine,"_check_survival_names"),pytest.MonkeyPatch.context() as mp:
    t.exact.test_repeated_restricted_difference_is_rejected(mp)
    print("late restricted-name collision caught")
with pytest.MonkeyPatch.context() as mp:
    t.panel.test_duplicate_longitudinal_contrasts_refuse(t.panel._fit(t.panel.simulate_ct(300,1)),mp)
    print("late panel contrast collision caught")
print("survivors",failed)
assert not failed

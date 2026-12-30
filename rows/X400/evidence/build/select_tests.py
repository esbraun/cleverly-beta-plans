"""Run from tmle. Search both test names and source, then narrow by proximity."""
import ast
import difflib
import re
from pathlib import Path

out=Path(__file__).parent
names=set()
for area in ["study","estimators/_arm_leverage","estimators/_estimand_kinds","estimators/_tuned_policies","estimators/mediation","estimators/iptw","estimators/tmle","longitudinal/blip","longitudinal/structural","sensitivity/omitted_variable","survival/engine","survival/longitudinal","survival/result"]:
    file=Path("src/cleverly",area+".py")
    s=file.read_text(encoding="utf8")
    b=(Path("../base")/file).read_text(encoding="utf8")
    lines=set()
    for tag,i,j,k,l in difflib.SequenceMatcher(None,b.splitlines(),s.splitlines(),autojunk=False).get_opcodes():
        if tag!="equal": lines.update(range(k+1,l+1))
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.FunctionDef) and any(n.lineno<=i<=n.end_lineno for i in lines):
            print(file.as_posix(),n.lineno,n.name)
            names.add(n.name)
names.update("TMLE CTMLE DRTMLE AdaptiveIPTW MediationTMLE IncrementalMediation StructuralNestedMean BlipProjection ContinuousSurvivalTMLE ContinuousLongitudinalTMLE CausalStudy RegimeMean RegimeContrast FittedPolicy stratum_alias blip_name incremental_block_names block_name reference_arm parameter_keys _learned_contrast_keys _check_parameter_names".split())
search=re.compile(r"\b(?:"+"|".join(sorted(names))+r")\b")
direct=re.compile(r"\b(?:_point_parameter_keys|_learned_contrast_keys|_check_incremental|_check_point_names|_preflight_fit_configuration|_retarget_detailed|_codes_read|point_arms_read|point_estimand_kind|regime_counts|axis_parameters|_node_design|_initial_inputs|check_point_tunings|resolve_point_policies|incremental_block_names|stratum_alias|blip_name|_check_parameter_names)\b")
near=re.compile(r"test_(?:parameter_owners|arm_leverage.*|cluster_population|clustered_leverage|estimand_floor.*|point_tuned_caps|fitted_policy|tuned_caps_atoms|scope_tuned_caps|adaptive_iptw_(?:api|regimes|status|surface|repeats|composite|exact|refusals)|blip_(?:node_fits|projection_.*|subpanel)|structural_(?:nested_mean|refusals|repeats|bootstrap|record|strata)|mediation_(?:incremental.*|tmle|api|effects|static|refusals|exact|bootstrap)|continuous_(?:survival|longitudinal)(?:_functionals|_causes|_bootstrap|_exact|_early_interval|_assessment|_refute|_underflow|_cost|_refusals)?|omitted_variable_(?:axes|boundaries|refusals)|learned_rule_(?:contrast|strata|optimal_compositions|natural_course|stacked)|influence_gateaux_learned_rule_contrast|bootstrap_resolved_estimands|serialization|fold_evaluated_strata_(?:refusals|exact)|point_treatment|strata|custom_targets|multi_arm|multiarm|study|causal_study|study_point|study_interventions|study_estimands|parameter_keys|targets|point_bootstrap|point_interventions|longitudinal_parameter_names|point_estimates|point_strata|documentation_api)")
all_files=[]
selected=[]
for f in sorted(Path("tests").rglob("test_*.py")):
    if f.name=="test_method_evidence.py": continue
    content=f.read_text(encoding="utf8")
    hits=set(search.findall(content))
    review="memory" in f.stem or f.stem.endswith("_sites") or bool(re.search(r"reviewed (?:functions|methods)|REVIEWED_FUNCTIONS",content,re.I))
    if hits or review:
        all_files.append(f.as_posix()+" "+" ".join(sorted(hits)))
        if direct.search(content) or review or near.fullmatch(f.stem):
            selected.append(f.as_posix())
print(len(all_files),"candidates",len(selected),"selected")
for name,items in [("candidates",all_files),("selected",selected)]:
    (out/(name+".txt")).write_text("\n".join(items)+"\n",encoding="utf8",newline="\n")

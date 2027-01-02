import re
from pathlib import Path
from tests.tiers import tier_of
p=Path(__file__).parent
files=sorted([*Path("tests/unit").glob("test*.py"),*Path("tests/e2e").glob("test*.py")])
static=[]; selected=[]; omitted=[]; excluded=[]
for f in files:
 s=f.read_text()
 if tier_of(f)=="static":
    if f.stem in {'test_canonical_line_endings','test_canonical_runner_parity','test_lean_checkout','test_study_seed_roots'} or re.search(r'CANONICAL\.(r?glob|iterdir)|ls-tree.*-l|(?:395701|935201|3963840[23]|40827031|41263017)',s):
        excluded.append(f)
    else: static.append(f)
    continue
 if not re.search(r'LTMLE|_follow_arms|_arms_read|RegimenFit|SequentialIPW|ParametricGFormula|DynamicRegimen|\bIPSI\b|\bSDR\b|_cluster_reference|longitudinal.*memory|baseline_memory_guard|survival_ctmle_memory_guard|reviewed.functions',s) and not re.search('longitudinal|ltmle|gformula|cluster',f.name): continue
 near=re.search(r'_follow_arms|_arms_read|_cluster_reference\(|reviewed functions',s) or re.search(r'longitudinal.*(cluster|memory|policy|mixed|mtp|stochastic|repeats|truncation_refit|ipsi|incremental|projection_pieces|event)|gformula_policy|baseline_memory_guard|survival_ctmle_memory_guard|ipsi_(e2e|exact_laws|construction)|parametric_gformula\.py|gformula_rule_support|clustered_cross_fitted_ltmle|ltmle_bootstrap|weighted_ltmle|^test_ltmle\.py|^test_ltmle_msm|ltmle_multivalue|cluster_jackknife|longitudinal_bound_refit_warning|ltmle.*(cluster|policy)|effective_cluster|cluster_reference|cluster_mass|cluster_status|sampled_cluster|arm_count|few_cluster_longitudinal',f.name)
 unsafe=re.search(r'395_?701|935_?201|39_?638_?40[23]|40_?827_?031|41_?263_?017|tests\.canonical|tests\.studies|CANONICAL\.',s)
 (selected if near and not unsafe and tier_of(f)=="every" else omitted).append(f)
for name,rows in [('static',static),('selected',selected),('omitted',omitted),('excluded',excluded)]:
 print(name,len(rows))
 (p/(name+'.txt')).write_text(''.join(str(f)+'\n' for f in rows))

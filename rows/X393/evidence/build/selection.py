"""Search all test sources and retain the nearest routes for local validation."""
from pathlib import Path
import re
from collections import Counter

out=Path(__file__).parent
patterns={
    "names":r"\b(?:_jackknife|_replicate_refit|_VarianceRefit|_bound_refit_witness|_bound_refit_message)\b",
    "variance":r"\b(?:cluster_variance|replicate_variance)\b",
    "engine":r"\b(?:LTMLE|ltmle|_SequentialEstimator|LongitudinalResult)\b",
    "helpers":r"ltmle_jackknife|replicate_ltmle_refit|few_cluster_floor_(?:l)?tmle|replicate_weight_ltmle|longitudinal_width_counts|_capability_sweep_support",
    "bounds":r"\bnode_bounds\b",
    "review":r"reviewed function|unreviewed.*reader",
}
special="""cluster_jackknife cluster_jackknife_fitted replicate_weights replicate_weights_longitudinal
replicate_weight_ltmle_design few_cluster_longitudinal_designs few_cluster_floor_design
serialization longitudinal_summary longitudinal_check_summaries summary_contract fit_warnings
learner_refit_warnings learner_assessment_longitudinal learner_assessment learner_assessment_families
assessment_contract refute_request_checks refute_sampled refit_configuration_preflight
hazard_walk_blocks hazard_limit_targets longitudinal_mixed_node_sites planned_fits_refit
bootstrap_fast_path ltmle_bootstrap threads_per_fit capability_row_sweep sweep_coverage
longitudinal_repeats longitudinal_bound_refit_warning longitudinal_node_bounds hazard_node_bounds
longitudinal_cluster_status positive_weight_nodes keep_learners_longitudinal""".split()
all_files={}
selected=[]
for p in sorted(Path("tests").rglob("test_*.py")):
    s=p.read_text(encoding="utf8")
    tags={name for name,pattern in patterns.items() if re.search(pattern,s)}
    if re.search(r"(longitudinal|survival|targeting_curve).*memory|memory.*longitudinal",p.stem):
        tags.add("memory")
    if p.stem[5:] in special:
        tags.add("plan")
    if tags:
        all_files[p.as_posix()]=sorted(tags)
    if p.name=="test_method_evidence.py":
        continue
    if tags & {"names","bounds","memory","review","plan"} or (
        "variance" in tags and ("engine" in tags or "helpers" in tags or "longitudinal" in p.name)
    ) or re.search(r"ltmle_jackknife|replicate_ltmle_refit|few_cluster_floor_(?:l)?tmle|replicate_weight_ltmle|longitudinal_width_counts",s):
        selected.append(p.as_posix())
(out/"search.txt").write_text("".join(k+" "+",".join(v)+"\n" for k,v in all_files.items()),newline="\n")
(out/"selected.txt").write_text("".join(p+"\n" for p in selected),newline="\n")
print(len(all_files),Counter(k for v in all_files.values() for k in v))
print(len(selected),"nearest files")


# The first selection exceeded an hour. Keep direct calls and the nearby contracts.
nearest="""longitudinal_bound_refit_warning cluster_jackknife cluster_jackknife_fitted
replicate_weights_longitudinal replicate_weights longitudinal_node_bounds hazard_node_bounds
hazard_walk_blocks longitudinal_repeats serialization longitudinal_summary
longitudinal_check_summaries learner_assessment_longitudinal learner_refit_warnings
refute_request_checks fit_warnings longitudinal_mixed_node_sites design_width_longitudinal
keep_learners_longitudinal few_folds threads_per_fit replicate_weight_ltmle_design
balance_bands_designs hazard_limit_targets positive_weight_nodes""".split()
tight=[p for p in selected if "memory" in all_files[p] or Path(p).stem[5:] in nearest]
assert all("names" not in tags or p in tight for p,tags in all_files.items())
(out/"nearest.txt").write_text("".join(p+"\n" for p in tight),newline="\n")
print(len(tight),"after time cutoff")

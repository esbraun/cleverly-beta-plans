"""Run in tmle after setup. Include tests using DR-TMLE even through a shared helper."""
from pathlib import Path
import re
root=Path("tests")
ev=Path(__file__).parent
names=set("""DRTMLE DRTMLEMethod NuisanceEstimates ReducedFit Classification guard_in_force reduced_families _uses_corrections _in_sample_learners classify _configuration_support _retarget_detailed retarget _nuisances _check_drtmle _refuse_classifier_regression_slots _fit_single _guard_note truncation_refusal point_settings _cannot_show ColumnLogistic CubicLogistic CubicLeastSquares""".split())
rx=re.compile(r'\b(?:'+'|'.join(sorted(names))+r')\b|\b(?:drtmle|tmle)\b|\.fit\(',re.I)
direct=re.compile(r'DRTMLE|guard_in_force|reduced_families|_uses_corrections|_in_sample_learners|_retarget_detailed|_check_drtmle|_refuse_classifier_regression_slots|_guard_note|truncation_refusal|ColumnLogistic|CubicLeastSquares|CubicLogistic|_configuration_support|point_settings|_cannot_show|_fit_single|_nuisances\(')
extra=re.compile('drtmle|test_reduced_|test_refuter_calibration_point|test_refutation_gate|test_support_fold_axis|band_defaults|test_keep_learners|known_mechanism_weights|test_few_folds|test_projection_fold_rank|test_sparse_arm_support|test_repeated_crossfit|test_learner_object_contract|test_duck_typed_learners|test_fold_policy_rules|test_arm_indexed_stacked|test_method_engine_options|test_support_reason_text|weightless_fold|fold_training_floor|weighted_cluster_preflight|memory|reviewed|test_support_rows|test_support_measurement|test_summary_and_message_accuracy|test_planned_fits|test_capability_row_predicates|test_arm_leverage|test_learner_assessment|test_documentation_settings|test_support_key|test_support_review_fixes|test_replicate_weights|test_estimated_weight_status|test_fit_record|test_in_sample_donsker_gate|test_split_plan|test_case_control|test_two_phase|test_weight_calibration|serialization|known_treatment|cluster_jackknife|replicate_weights|documentation_api|assessment_contract|fit_record|plotting_result_matrix|capability_row_sweep|support_cases|test_test_tiers|test_model_columns')
all_files={}
for p in sorted(root.rglob('test_*.py')):
 if p.name=='test_method_evidence.py':continue
 s=p.read_text(encoding='utf8')
 hits=rx.findall(s)
 if not hits and not extra.search(p.name) and not re.search('reviewed functions|\\bREVIEWED',s,re.I): continue
 score=1000 if extra.search(p.name) or re.search('reviewed functions|\\bREVIEWED',s,re.I) or 'drtmle' in p.name else 0
 score+=len(direct.findall(s))*10+int('drtmle' in s)*5+int('retarget(' in s)*4+int('TMLE(' in s)
 all_files[p.as_posix()]=score
selected=sorted(sorted(all_files,key=all_files.get,reverse=True)[:132])
for name,files in [('found',all_files),('selected',selected)]:
 (ev/(name+'.txt')).write_text('\n'.join(files)+'\n',newline='\n')
 print(name,len(files))

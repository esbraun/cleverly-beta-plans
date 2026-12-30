"""Search test source and rank direct coverage of the correction ahead of transitive uses."""
from pathlib import Path
import re
here=Path(__file__).parent
source=re.compile(r"\b(correct|_linear_correct|_guard_curve|_guard_fraction|first_order_curve|ScorePiece|DecidingDesign|DecidingCombination|ReplicateForm|_Projection|workspace|guard_workspace|PointCounts|BlipCounts|blip_prediction|blip_counts|_point_memory_prediction|replicate_columns|MSM|BlipProjection|ConditionalContrast|EffectModification|ControlledDirectEffect|IPSI|SDR|LTMLE|StructuralNestedMean|TMLE|assess_score|correct_working_model|_projection_leverage|predict)\b|msm=|effect_modification=|first_order_projection|reviewed.function|REVIEWED\b")
near=re.compile(r"\b(_projection_leverage|ScorePiece|DecidingDesign|DecidingCombination|ReplicateForm|_Projection|PointCounts|BlipCounts|blip_prediction|blip_counts|_point_memory_prediction|replicate_columns|correct_working_model)\b|first_order_projection|reviewed.function|REVIEWED\b")
names=re.compile(r"projection|_msm|blip_|silent|replicate_weights|replicate_projection|joint_reference|hazard_walk_blocks|structural_leverage|arm_leverage|serialization|score_assessment_tmle|ipsi_e2e|deciding|memory_guard|mixed_node_sites|test_test_tiers")
found=[];run=[]
for path in sorted(Path("tests").rglob("test_*.py")):
    if path.stem=="test_method_evidence":continue
    text=path.read_text()
    if source.search(text) or names.search(path.stem):
        found.append(path.as_posix())
        if near.search(text) or names.search(path.stem):
            run.append(path.as_posix())
for key,items in [('hits',found),('near',run)]:
    (here/(key+'.txt')).write_text('\n'.join(items)+'\n',newline='\n')
    print(key,len(items))
targets=run
priority=re.compile(r'projection|leverage|deciding|memory_guard|silent|joint_reference|serialization|hazard_walk_blocks|planned_fits_refit|mixed_node_sites|longitudinal_msm|hazard_msm|ipsi_e2e|score_assessment_tmle|continuous_msm|replicate_weights|stratified_msm_exact|test_test_tiers')
skip=re.compile(r'(_design|_run|_study_design|_sites|_memory_guard_drift|_memory_guard_joint|_memory_guard_pooled|_test_tiers)\.py|isotonic|density_projection|survival_ctmle|riesz_memory|baseline_memory|arm_leverage_(derived|compositions)|continuous_msm_assessment')
files=[f for f in targets if priority.search(f) and not skip.search(f)]
files += ["tests/unit/test_"+stem+".py" for stem in ("recorded_before","test_tiers","bootstrap_fast_path","refusal_codes","working_model_constant_cells","msm","longitudinal_memory_guard_drift","longitudinal_memory_guard_joint","longitudinal_memory_guard_pooled","longitudinal_mixed_node_sites")]
files=sorted(set(files))
(here/"selected.txt").write_text("\n".join(files)+"\n",newline="\n")
print(len(files))
already={"test_blip_memory_guard","test_point_memory_guard","test_longitudinal_mixed_node_sites"}
(here/"batch.txt").write_text("".join(f+"\n" for f in files if Path(f).stem not in already),newline="\n")

"""Search tests for changed symbols, reviewing lists, and the route families."""
from pathlib import Path
import re
root=Path('tests')
broad=r'\b(?:_Axis|_axis|_softplus_change|_difference_columns|_log_ratio_numerators|_target_scores|_alternate_log_ratio|_one_step_estimates|score_assessment|_pair_lost|_PairLoading|_corrected_scores|_SilentScores|_external_score|_assess_score_with_fit|assess_score|targeting_curve|Corrected|_projection_leverage|ScoreAssessment|DecidingCombination|_REDUCED_SPAN_BOUND|_SPAN_NEGLIGIBLE|_PAIR_ERROR_BOUND|_PAIR_OUTSIDE_BOUND|_LARGEST_SCORE|_ROUNDINGS|_external_score_on|_score_block|_ScoreLoading|EffectModification|ConditionalContrast|MSM|BlipProjection)\b|\.(?:mapped|keeping|coefficient|rows|calibration|paired|corrected)\b|\b(?:effect_modification|msm|blip_projection)\s*=|reviewed.{0,30}function|function.{0,30}reviewed'
direct=broad.split('|EffectModification')[0]+r')\b|\.(?:keeping|coefficient|corrected)\b|reviewed.{0,30}function|function.{0,30}reviewed'
names=r'memory|^test_(?:score_assessment|score_silent|projection_|replicate_projection|targeting_curves|conditional_contrast|working_model_constant|longitudinal_projection|longitudinal_msm$|blip_projection_(?:record|exact)|projection_leverage|causal_study$|exact_hot_paths|.*reviewed|.*_sites$)'
files=[]
for p in sorted(root.rglob('test_*.py')):
 if p.stem=='test_method_evidence':continue
 s=p.read_text(encoding='utf8')
 if re.search(names,p.stem) or re.search(broad,s):files.append((p,bool(re.search(direct,s) or re.search(names,p.stem))))
print('broad',len(files),'direct',sum(d for p,d in files))
for which,items in [('broad',files),('near',[(p,d) for p,d in files if d or len(files)<=150])]:
 Path(__file__).with_name(which+'.txt').write_text(''.join(p.as_posix()+'\n' for p,_ in items),newline='\n')

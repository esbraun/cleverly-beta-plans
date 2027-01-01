"""Find test modules referring to changed library routines, ignoring prose."""
import ast
from pathlib import Path
names = set("""_level_findings _with_level_findings _point_findings _retention_record _solve_key
_estimates_for _stratum_estimates score_verdict_support _calibration_shifts _retarget_detailed
with_arm_leverage with_draw_leverage _cluster_cells read_record _with_score_verdict fit_trial_effect
_annotate_interval refresh_inputs stamp_inference restamp_cluster_reference jackknife_estimates
replicate_estimates refit_estimates _point_records _regimen_record _retention_record
with_readings _distance worst_score fold_average""".split())
for path in sorted(Path('tests/unit').glob('test_*.py')):
    s=path.read_text()
    if not any(n in s for n in names): continue
    hits=set()
    for obj in ast.walk(ast.parse(s)):
        key = obj.attr if isinstance(obj,ast.Attribute) else obj.id if isinstance(obj,ast.Name) else None
        if key in names: hits.add(key)
    if hits: print(path, *sorted(hits))

"""Selected tests plus optional runs of the static tier and build mutations."""
import subprocess,sys,re,runpy,time
from pathlib import Path
here=Path(__file__).resolve().parent
tier=runpy.run_path('tmle/tests/tiers.py')['tier_of']
near=set((here.parent/'build/near.txt').read_text().splitlines())
focus={'score_assessment_tmle','score_silent_cells','projection_fold_rank','projection_pull_factors','projection_guard','projection_leverage','replicate_projection_leverage','conditional_contrast','longitudinal_parameter_names','recorded_before'}
for path in Path('tmle/tests/unit').glob('test_*.py'):
    if path.stem=='test_method_evidence': continue
    if re.search(r'cleverly\.(effect_curves|study) import|from cleverly import (study|effect_curves)|_projection_leverage|\b(assess_score|targeting_curve|_regimen_roles)\b',path.read_text(encoding='utf8')) or path.stem in {'test_few_folds','test_support_fold_axis','test_weightless_fold','test_hazard_walk_blocks','test_study_source_columns','test_score_label','test_study_drivers','test_conditional_projection_design'}:
        near.add(path.relative_to('tmle').as_posix())
core={f'tests/unit/test_{stem}.py' for stem in focus}
files=near|core
groups={key:sorted(f for f in files if tier(Path(f))!='static' and (f in core)==(key=='core')) for key in ['core','modules']}
for key,paths in groups.items():
    assert all((Path('tmle')/path).exists() for path in paths)
    (here/(key+'.lst')).write_text(''.join(f+'\n' for f in paths),newline='\n')
    print(key,len(paths),flush=True)
start=time.monotonic()
for key in sys.argv[1:]:
    cmd=['-m','pytest','-q','-n','2','--dist','loadgroup','--tb=short']
    if key=='mutations':cmd=['-u','../plans/rows/X381/evidence/build/mutations.py']
    elif key=='static':cmd+=['tests/unit']
    else:cmd+=groups[key]
    if time.monotonic()-start>=3600:break
    subprocess.run([sys.executable,here/'run.py','tmle',key,*cmd])

"""Local checks, including the repository's numpydoc checks without Sphinx's optional UI packages."""
from pathlib import Path
import sys,runpy,subprocess,os
import cleverly
from numpydoc.validate import validate
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()))
assert Path(cleverly.__file__).resolve().is_relative_to(Path("src").resolve())
for args in [('ruff','check','.'),('ruff','format','--check','.'),('mypy',)]:
 r=subprocess.run([sys.executable,'-m',*args])
 print(*args,'status',r.returncode)
checks=runpy.run_path("docs/conf.py")["numpydoc_validation_checks"]
for module,objects in [('effect_curves',['_alternate_log_ratio','score_assessment','_corrected_scores','_SilentScores','_Axis','_PairLoading']),('study',['IdentifiedEffect.assess_score']),('inference._projection_leverage',['Corrected','Corrected.mapped'])]:
 for obj in objects:
  errors=validate('cleverly.'+module+'.'+obj)['errors']
  print(obj,[x for x in errors if x[0] in checks])

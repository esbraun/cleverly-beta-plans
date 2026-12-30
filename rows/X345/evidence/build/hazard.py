from pathlib import Path
import runpy,json,warnings
import cleverly as c
from tests.unit.test_hazard_msm import LAW,_fit,_msm
warnings.filterwarnings('ignore')
tree=Path.cwd()
print(tree.name,Path(c.__file__).relative_to(tree))
frame=LAW.frame()
result=_fit(LAW,_msm(),frame=frame.assign(Y2=frame.Y2*0))
for k,e in result.estimates.items():
    print(k,e.psi.hex(),e.plugin_std_error.hex(),e.inference,e.support.label,e.support.row)
t=runpy.run_path(str(tree.parent/"tmle/tests/unit/test_constant_arm_any_outcome.py"))
d=t["frame"](0.)
settings=t["settings"]()
settings.pop("treatment_learner")
try:
    r=t["study"](d).identify(c.ATE()).estimate(method=c.RieszTMLEMethod(),**settings)
    print(r["ate"].inference)
except c.CleverlyError as exc:print(type(exc).__name__,str(exc)[:220])

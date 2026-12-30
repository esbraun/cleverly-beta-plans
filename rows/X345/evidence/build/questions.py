"""T1 and T18 witnesses. Run inside tmle."""
from pathlib import Path
from importlib import import_module
from unittest.mock import patch
from tests.unit.test_constant_arm_any_outcome import frame, point, study, settings
from cleverly.sensitivity import ConfounderStrengthGrid
import cleverly as c
print(Path(c.__file__).relative_to(Path.cwd()))
d=frame(0.)
a=point(d,("att",))["att"]
with patch.object(import_module("cleverly.estimators.tmle"),"constant_outcome_cells",return_value=frozenset()):
    b=point(d,("att",))["att"]
for e in (a,b):print(e.inference,e.psi,e.plugin_std_error)
r=study(d).identify(c.ATT()).estimate(**settings())
s=r.sensitivity.simulated_confounding(estimand="att",grid=ConfounderStrengthGrid(treatment=(0.,.1),outcome=(0.,.5)))
print(r["att"].inference,len(s.cells),len(s.failures),s.original_estimate)
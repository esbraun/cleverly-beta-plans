"""Run the site's numpydoc checks on the edited class without the notebook extensions."""
import runpy
from numpydoc.validate import validate
checks = runpy.run_path("docs/conf.py")["numpydoc_validation_checks"]
errors = validate("cleverly.longitudinal.LTMLE")["errors"]
found = [(code,detail) for code,detail in errors if code in checks]
assert not found,found
print("LTMLE passed",*sorted(checks))


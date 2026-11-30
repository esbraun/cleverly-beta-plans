import sys
from pathlib import Path
from tests.canonical.declared_run import run
from tests.canonical.mtp_pricing_censored.regenerate import REFERENCE
from tests.studies import mediation_static, mediation_static_properties
mediation_static.PRIMARY_N = mediation_static.N
here = Path('/home/user/cleverly-tmle/tests/canonical/mediation_static')
run(mediation_static, mediation_static_properties, here=here, reference=REFERENCE)

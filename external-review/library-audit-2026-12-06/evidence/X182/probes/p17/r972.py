import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from cleverly.longitudinal import StructuralNestedMean
from tests.unit.test_eliminated_competing_law import _law
law = _law(False)
check("972 SNM.fit(eliminate=)", lambda: StructuralNestedMean().fit(law.frame(), eliminate=["death"], **law.fit_columns()), "CapabilityError","api_redirection","LTMLE")
try: StructuralNestedMean().fit(law.frame(), eliminate=["death"], **law.fit_columns())
except Exception as e: print("   full:", str(e))

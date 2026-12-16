import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from tests.unit import test_separable_effects_law as t
law = t._law()
frame = t._blocked(law.frame(), level=1, node=2, code="death")
check("1000 separable positivity", lambda: t._ltmle(regimens={"a2": 2, "sep": t.SEPARABLE}).fit(frame, **law.fit_columns()), None, "invalid_declaration", "positivity \\(7\\)")
try: t._ltmle(regimens={"a2": 2, "sep": t.SEPARABLE}).fit(frame, **law.fit_columns())
except Exception as e: print("   full:", type(e).__name__, str(e)[:500])

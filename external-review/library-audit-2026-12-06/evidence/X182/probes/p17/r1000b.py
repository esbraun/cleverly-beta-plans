import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from tests.unit import test_separable_effects_law as t
from tests.discrete_law_point_survival import CellMeans
calls=[]
class Cnt(CellMeans):
    def fit(self,*a,**k):
        calls.append(1); return super().fit(*a,**k)
law = t._law()
frame = t._blocked(law.frame(), level=1, node=2, code="death")
l = t._ltmle(regimens={"a2":2,"sep":t.SEPARABLE}, outcome_learner=Cnt())
try: l.fit(frame, **law.fit_columns())
except Exception as e: print(type(e).__name__, e.refusal.reason, "| outcome-learner fits before refusal:", len(calls))
calls.clear()
try: t._ltmle(regimens={"a2":2,"sep":t.SEPARABLE}, outcome_learner=Cnt()).fit(law.frame(), **law.fit_columns()); print("control (unblocked) outcome fits:", len(calls))
except Exception as e: print("control raised", e)

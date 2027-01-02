"""One fixed panel and one model specification across regimen types."""
import warnings
from cleverly.longitudinal import ParametricGFormula as PG,DynamicRegimen
from cleverly.interventions import Incremental
from tests.unit.test_unseen_history_share import HALF
from tests.unit.test_gformula_policy_tilt import panel
from sklearn.linear_model import LogisticRegression
frame=panel()
frame["wt"]=1+.2*frame.W
tilt=Incremental(2.)
for name,kw,roles in [("GLM",{},{}),("adaptive",{"outcome_learner":LogisticRegression()},{}),
                      ("estimated",{},{"weights":"wt","weights_estimated":True})]:
    for a,b in [(HALF,HALF),(tilt,tilt),(HALF,tilt),(tilt,HALF)]:
        with warnings.catch_warnings(record=True) as ws:
            warnings.simplefilter("always")
            x=PG({"q":DynamicRegimen("q",(a,b))},random_state=173,simultaneous=False,**kw).fit(
                frame,outcome="Y",baseline=["W"],time_varying=[[],["L"]],treatment=["A","B"],**roles)
            e=x.estimates["ey_regimen[q]"]
            print(name,type(a).__name__,type(b).__name__,x.inference_status,e.support.label,
                  e.support.row,[w.category.__name__ for w in ws])

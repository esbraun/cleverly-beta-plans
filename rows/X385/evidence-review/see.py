import warnings, proto
from tests.unit.test_isotonic_projection import _frame, _learners, COLUMNS
from cleverly.longitudinal import LTMLE, DynamicRegimen
warnings.filterwarnings("ignore")
rule=DynamicRegimen("r",(lambda h:1.*(h["W1"]>.6),),rule_kind="known")
def fit(s):
    return LTMLE({"r":rule},n_folds=1,random_state=0,isotonic=True,
        **_learners()).fit(_frame(s),**COLUMNS)
print(_frame(36).iloc[:3])
for s in range(40):
    r=fit(s)
    if r.isotonic_moves: print(s,r.isotonic_moves,[proto.constant_levels(r.data,x) for x in r.fits.values()],[e.inference for e in r.estimates.values()])

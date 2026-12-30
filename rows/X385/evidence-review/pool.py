import warnings, proto
from tests.unit.test_isotonic_projection import _frame, _learners, COLUMNS
from cleverly.longitudinal import LTMLE, DynamicRegimen
warnings.filterwarnings("ignore")
rule=DynamicRegimen("r",(lambda h:1.*(h["W1"]>.6),),rule_kind="known")
def fit(s):
    return LTMLE({"r":rule},n_folds=3,random_state=0,isotonic=True,
        **_learners()).fit(_frame(s).assign(U=lambda f:__import__("numpy").random.default_rng(s).normal(size=len(f))),**{**COLUMNS,"baseline":["W1","W2","U"]})
for s in range(80):
    r=fit(s)
    if r.isotonic_moves:
        ids=[m[2]-1 for m in r.isotonic_moves]
        flat=[bool(proto.constant_levels(r.data,x)) for x in r.fits.values()]
        if len(ids)==2 and sum(flat[j] for j in ids)==1 and all(list(r.estimates.values())[j].supplies_inference for j in ids):
            print(s,[(m[2],round(m[3],6),round(m[4],6)) for m in r.isotonic_moves],flat)
            proto.install()
            print([e.supplies_inference for e in fit(s).estimates.values()],[not any(flat[j] for j in ids)]*2)
            break

import sys, warnings
sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X164/probes')
import _law5
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import Repeated
from cleverly.inference.sparse import influence_report
from cleverly.longitudinal import SDR
for seed in (291000, 291001):
    frame=_law5.draw(2000, seed)
    with warnings.catch_warnings(record=True) as c:
        warnings.simplefilter("always")
        r=SDR({"always":1,"never":0}, reference="never", n_folds=1,
          outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(),
          treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000),
          random_state=seed, simultaneous=False).fit(frame, outcome=Repeated([f"Y{t}" for t in range(1,6)]), **_law5.roles())
    msg=[str(w.message) for w in c if type(w.message).__name__=="SparseInfluenceWarning"]
    rep=influence_report(r.estimates)
    print("flagged in report order:", [row.name for row in rep.rows if row.sparse])
    print("message head:", msg[0][:900] if msg else None)
    print("contrast named:", "ate_regimen[always vs never @ t=5]" in (msg[0] if msg else ""))

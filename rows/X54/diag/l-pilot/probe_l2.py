import warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.longitudinal import LTMLE, DynamicRegimen, Repeated
from cleverly.msm import MSM
from cleverly.learners import GLM
from cleverly.datasets.longitudinal import make_longitudinal_competing, make_longitudinal_repeated
from tests.studies import few_cluster_floor_tmle as src
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies import clustered_longitudinal_laws as law
from tests.studies.clustered_crossfit_ltmle import NODES, ID
from tests.studies.clustered_few_cluster_tmle import fit_cleverly

def show(tag, fn):
    try:
        res = fn()
        for name, est in res.items():
            print(f"{tag:22s} {name:60s} {est.inference:30s} df={est.reference_df}")
    except Exception as e:
        print(f"{tag:22s} REFUSED {type(e).__name__}: {str(e)[:300]}")
J = 8
f1 = src.draw("unequal_informative", J, 11)
dur = {"always": 1.0, "never": 0.0}
msm = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dur[str(lab)])]), terms=("(intercept)", "a"), design_kind="known")
show("insample msm", lambda: dict(LTMLE({"never":0,"always":1}, msm=msm, n_folds=1, simultaneous=False, **src.ltmle_settings()).fit(f1, outcome="Y", treatment=["A"], baseline=["W1","W2"], id="cluster").estimates))
fx, _ = xl.draw("equal40", J, 11)
s = xl.subject(J); s.reference = None
dur2 = {"always": 2.0, "never": 0.0, "treat then continue if l2 positive": 1.5}
msm2 = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dur2[str(lab)])]), terms=("(intercept)", "duration"), design_kind="known")
s.msm = msm2
show("xfit msm", lambda: dict(s.fit(fx, outcome="Y", id=ID, **NODES).estimates))
show("xfit rule", lambda: dict(xl.subject(J).fit(fx, outcome="Y", id=ID, **NODES).estimates))
fc, _ = make_longitudinal_competing(n=J*40, seed=3, censoring=True, backend="pandas")
fc["id"] = np.repeat(np.arange(J), 40).astype(float)
show("xfit competing", lambda: dict(LTMLE({"never":0,"always":1}, reference="never", n_folds=min(5,J), simultaneous=False, outcome_learner=GLM(), pseudo_learner=GLM(), random_state=0).fit(fc, outcome={"relapse": ("R1","R2"), "death": ("D1","D2")}, id="id", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"]).estimates))
fr, _ = make_longitudinal_repeated(n=J*40, seed=7, backend="pandas")
fr["id"] = np.repeat(np.arange(J), 40).astype(float)
show("xfit repeated", lambda: dict(LTMLE({"never":0,"always":1}, reference="never", n_folds=min(5,J), simultaneous=False, outcome_learner=GLM(), pseudo_learner=GLM(), random_state=0).fit(fr, outcome=Repeated(["Y1","Y2","Y3"]), id="id", treatment=["A1","A2","A3"], baseline=["W"], time_varying=[[],["L2"],["L3"]], censoring=["C1","C2","C3"]).estimates))
# end-of-study, no censoring for cross-fit (other censoring pattern)
fx2 = fx.copy()
nodes2 = {k: v for k, v in NODES.items() if k != "censoring"}
show("xfit nocens", lambda: dict(xl.subject(J, censoring_learner=None).fit(fx2.dropna(subset=["Y"]), outcome="Y", id=ID, **nodes2).estimates))
# in-sample on the 2-node design
show("insample 2node", lambda: dict(xl.subject(J, n_folds=1).fit(fx, outcome="Y", id=ID, **NODES).estimates))

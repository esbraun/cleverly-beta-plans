import warnings, time
warnings.simplefilter("ignore")
import numpy as np
from cleverly.msm import MSM
from cleverly.longitudinal import LTMLE
from cleverly.learners import GLM
from cleverly.datasets.longitudinal import make_longitudinal_competing
from tests.studies import few_cluster_floor_ltmle as xl
from tests.studies import clustered_longitudinal_laws as law
from tests.studies.clustered_crossfit_ltmle import NODES, ID
from tests.studies import few_cluster_floor as floor
J, R = 10, 15
def timeit(tag, fn):
    t = time.process_time(); ok = 0
    for r in range(R):
        try: fn(r); ok += 1
        except Exception as e: err = str(e)[:80]
    print(f"{tag:30s} {(time.process_time()-t)/R:.3f} s/fit ok={ok}/{R}", flush=True)
timeit("xfit end-of-study", lambda r: xl.subject(J).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
timeit("insample 2-node", lambda r: xl.subject(J, n_folds=1).fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES))
timeit("xfit survival", lambda r: xl.subject(J).fit(law.draw_survival(J, "equal40", r)[0], outcome=["Y1","Y2"], id=ID, **NODES))
dur = {"always": 2.0, "never": 0.0, "treat then continue if l2 positive": 1.5}
msm = MSM(design=lambda lab, h, rows: np.column_stack([np.ones(len(rows)), np.full(len(rows), dur[str(lab)]), rows["W1"], dur[str(lab)]*rows["W1"]]), terms=("1","d","w1","d:w1"), design_kind="known")
def fm(r):
    s = xl.subject(J, msm=msm); s.reference = None
    s.fit(xl.draw("equal40", J, r)[0], outcome="Y", id=ID, **NODES)
timeit("xfit msm", fm)
def fc(r):
    f, _ = make_longitudinal_competing(n=J*40, seed=r, censoring=True, backend="pandas"); f["id"] = np.repeat(np.arange(J), 40).astype(float)
    LTMLE({"never":0,"always":1}, reference="never", n_folds=5, simultaneous=False, random_state=0,
          outcome_learner=floor.ParametricQuasiBinomialGLM(numerical_separation=True), pseudo_learner=floor.ParametricQuasiBinomialGLM(numerical_separation=True),
          treatment_learner=GLM(family="binomial"), censoring_learner=GLM(family="binomial"), competing_learner=GLM(family="binomial")).fit(
          f, outcome={"relapse": ("R1","R2"), "death": ("D1","D2")}, id="id", treatment=["A1","A2"], baseline=["W1","W2"], time_varying=[[],["L2"]], censoring=["C1","C2"])
timeit("xfit competing (GLM mech)", fc)

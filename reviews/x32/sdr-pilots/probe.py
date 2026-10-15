import sys, time, json, warnings
warnings.filterwarnings("ignore")
import numpy as np
from cleverly.longitudinal import SDR, LTMLE
from cleverly.datasets import make_longitudinal_repeated
from tests.studies import sdr_repeated_properties as P
from tests.studies.canonical_ltmle_repeated import GATED_LABELS, TRUTH, label_estimand, COLUMNS, KnownRepeatedMechanism
from tests.studies.canonical_ltmle import G_BOUNDS
from tests.studies.evidence.properties import reported_inference
from tests.studies.ltmle_repeated_properties import CellMeansBackoff, regimens
from tests.studies.fractional_glm import QuasiBinomialGLM

def run(kind, frame):
    if kind == "sdr_c1":
        return P.fit(frame, "in_sample")
    if kind == "sdr_known":
        return SDR(regimens(), reference="never", outcome_learner=CellMeansBackoff(), pseudo_learner=CellMeansBackoff(),
                   treatment_learner=KnownRepeatedMechanism("treatment"), censoring_learner=KnownRepeatedMechanism("censoring"),
                   n_folds=1, g_bounds=G_BOUNDS, random_state=0).fit(frame, **COLUMNS)
    if kind == "ltmle_c1":
        return LTMLE(regimens(), reference="never", outcome_learner=CellMeansBackoff(), pseudo_learner=CellMeansBackoff(),
                   treatment_learner=QuasiBinomialGLM(), censoring_learner=QuasiBinomialGLM(),
                   n_folds=1, g_bounds=G_BOUNDS, max_iter=100, tol=1e-10, random_state=0).fit(frame, **COLUMNS)
    if kind == "sdr_glmq":
        return SDR(regimens(), reference="never", outcome_learner=QuasiBinomialGLM(), pseudo_learner=QuasiBinomialGLM(),
                   treatment_learner=QuasiBinomialGLM(), censoring_learner=QuasiBinomialGLM(),
                   n_folds=1, g_bounds=G_BOUNDS, random_state=0).fit(frame, **COLUMNS)

n = int(sys.argv[1]); start = int(sys.argv[2]); stop = int(sys.argv[3]); kinds = sys.argv[4].split(","); out = sys.argv[5]
with open(out, "a") as fh:
    for r in range(start, stop):
        frame, _ = make_longitudinal_repeated(n=n, seed=900_000 + 7919 * r + n, censoring=True, backend="pandas")
        for kind in kinds:
            t = time.time()
            res = run(kind, frame)
            for name in GATED_LABELS:
                est = res[label_estimand(name)]
                se, lo, hi = reported_inference(est)
                fh.write(json.dumps(dict(n=n, r=r, kind=kind, label=name, est=float(est.psi), se=float(se), secs=time.time() - t)) + "\n")
        fh.flush()

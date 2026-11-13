import time, warnings
warnings.simplefilter("ignore")
from cleverly.learners import SuperLearner
from tests.studies import canonical_mtp_boundaries as S, mtp_boundaries_common as B
frame = B.sample_b(4000, 77)
t0 = time.time()
res = S.fit(frame, "B", (S.REFERENCE, "p4"), estimator="sdr", outcome="correct",
            pseudo_learner=SuperLearner(task="regression", clip=None, random_state=0, n_jobs=1))
e = res["ate_regimen[p4 vs natural]"]
print("SDR p4 n=4000, CorrectOutcome + default-form SuperLearner pseudo:", round(time.time() - t0, 1), "s", e.psi, e.std_error, B.contrast("p4"))

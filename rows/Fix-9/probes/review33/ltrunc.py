"""Review 3.3: does longitudinal_truncation_curve move a continuous-node MTP fit (LTMLE), per route?"""
import sys, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-review31/src0/src"); sys.path.insert(0, "/tmp/claude-0/fix9-review31/src0")
from tests.studies import canonical_longitudinal_mtp as S
from tests.studies import longitudinal_mtp_common as C
from cleverly.longitudinal.estimator import LTMLE, longitudinal_truncation_curve
from sklearn.linear_model import LinearRegression, LogisticRegression
warnings.simplefilter("ignore")
frame = C.sample_continuous(600, 3)
for ratio in ("classifier", "density"):
    res = LTMLE(S.regimens(S.CONTINUOUS), reference=S.REFERENCE, outcome_learner=LinearRegression(),
                treatment_learner=LogisticRegression(max_iter=2000), n_folds=1, ratio=ratio,
                simultaneous=False, random_state=0).fit(
        frame, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]],
        continuous_treatment=["A1", "A2"])
    print(ratio, "g_bounds", res.estimator.g_bounds if hasattr(res, "estimator") and res.estimator is not None else None)
    try:
        tc = longitudinal_truncation_curve(res, [0.0001, 0.01, 0.1, 0.3, 0.6])
        print(tc.iloc[:, :5].to_string())
    except Exception as e:
        print("refused:", type(e).__name__, str(e)[:300])

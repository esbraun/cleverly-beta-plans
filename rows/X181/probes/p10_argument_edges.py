"""X181 p10: argument edge cases on the point diagnostic plots (C3, C4)."""
import warnings; warnings.simplefilter("ignore")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
import cleverly.plotting as P
frame, _ = make_linear_ate(n=300, seed=0)
r = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))).identify(ATE()).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0, n_bootstrap=60)
def t(tag, f):
    plt.close("all")
    try:
        fig = f(); print(tag, "draws;", P.notes(fig)[:2])
    except Exception as ex:
        print(tag, type(ex).__name__, str(ex)[:150])
for lv in (95, 1.0, 0.0, -0.1, 0.8):
    t(f"bootstrap bare level={lv}", lambda: P.bootstrap(r.bootstrap, level=lv))
t("bootstrap fit level=0.8 (ignored, documented)", lambda: P.bootstrap(r, level=0.8))
t("BootstrapResult.interval alpha=-94", lambda: r.bootstrap.interval("ate", -94))
t("balance max_covariates=0", lambda: P.balance(r, max_covariates=0))
t("balance page=0", lambda: P.balance(r, page=0))
t("balance page=1.5", lambda: P.balance(r, page=1.5))
t("influence max_points=3", lambda: P.influence(r, max_points=3))
t("influence name=zz", lambda: P.influence(r, name="zz"))
t("calibration regimen= on a point fit", lambda: P.calibration(r, regimen="x"))
t("learners on a fit with no Super Learner", lambda: P.learners(r))
t("overlap labels keyed by str on int arms", lambda: P.overlap(r, labels={"1": "t", "0": "c"}))
t("bootstrap unknown name", lambda: P.bootstrap(r, name="nope"))

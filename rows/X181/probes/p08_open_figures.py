"""X181 p08: figures left open by repeated plot calls (X180-F3; X181 does not refile it)."""
import warnings
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
import cleverly.plotting as P
frame, _ = make_linear_ate(n=300, seed=0)
r = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))).identify(ATE()).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=0)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    for i in range(22):
        fig = P.overlap(r); fig.savefig("/dev/null", format="png")
print("open figures:", len(plt.get_fignums()))
print(sorted({f"{x.category.__name__}: {str(x.message)[:140]}" for x in w}))

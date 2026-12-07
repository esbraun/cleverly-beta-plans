"""C3 names: a column name with two dollar signs reaches an axis label; does savefig still work?

Run from the cleverly-tmle clone."""
import warnings, io
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate
import cleverly.plotting as P
warnings.simplefilter("ignore")
for name in ["spend in $ (2024 $)", "cost_$x^{2$", "Y"]:
    f, _ = make_linear_ate(n=300, seed=0)
    f = f.rename(columns={"Y": name})
    r = CausalStudy(f, design=PointTreatment(outcome=name, treatment="A", adjustment=("W1", "W2", "W3", "W4"))).identify(ATE()).estimate(
        outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
    try:
        fig = r.plot(); lab = fig.axes[0].get_xlabel()
        fig.savefig(io.BytesIO(), format="png")
        print(f"{name!r:28s} xlabel {lab!r}: savefig ok")
    except Exception as e:
        print(f"{name!r:28s} {type(e).__name__}: {str(e).splitlines()[0][:120]}")
    plt.close("all")

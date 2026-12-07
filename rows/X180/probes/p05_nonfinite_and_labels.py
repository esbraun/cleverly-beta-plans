"""C3 and T13 on forest and curve: non-finite numbers, withheld inference, interval labels.

Run from the cleverly-tmle clone."""
import warnings, dataclasses, traceback
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate
import cleverly.plotting as P
warnings.simplefilter("ignore")

f, _ = make_linear_ate(n=300, seed=0)
r = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))).identify(ATE()).estimate(
    outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(), cross_fit=False, random_state=0)
e = r["ate"]

def show(label, fn):
    before = set(plt.get_fignums())
    try:
        fig = fn()
        ax = fig.axes[0]
        txt = [t.get_text() for a in fig.axes for t in a.texts][:6]
        print(f"{label:40s} draws; xlim {np.round(ax.get_xlim(), 3).tolist()} texts {txt} notes {[n[:70] for n in P.notes(fig)]}")
    except Exception as ex:
        fr = traceback.extract_tb(ex.__traceback__)[-1]
        print(f"{label:40s} {type(ex).__name__}: {str(ex)[:120]} @{fr.filename.split('src/')[-1].split('site-packages/')[-1]}:{fr.lineno}"
              f" stray={len(set(plt.get_fignums()) - before)}")
    plt.close("all")

show("finite", lambda: P.forest(e))
show("psi NaN", lambda: P.forest(dataclasses.replace(e, psi=float("nan"))))
show("psi inf", lambda: P.forest(dataclasses.replace(e, psi=float("inf"))))
show("variance NaN", lambda: P.forest(dataclasses.replace(e, variance=float("nan"))))
show("variance inf", lambda: P.forest(dataclasses.replace(e, variance=float("inf"))))
show("variance 0", lambda: P.forest(dataclasses.replace(e, variance=0.0)))
show("variance negative", lambda: P.forest(dataclasses.replace(e, variance=-1.0)))
show("mapping NaN + finite", lambda: P.forest({"a": dataclasses.replace(e, psi=float("nan")), "b": e}))
show("psi 1e12", lambda: P.forest(dataclasses.replace(e, psi=1e12)))
show("two estimates, one huge spread", lambda: P.forest({"a": e, "b": dataclasses.replace(e, variance=1e10)}))
show("truth NaN", lambda: P.forest(e, truth=float("nan")))
show("truth inf", lambda: P.forest(e, truth=float("inf")))
show("label with mathtext $x_1$", lambda: P.forest({"$x_1$ dollar $5": e}))
show("1000 rows via mapping", lambda: P.forest({f"row{i}": e for i in range(1000)}))

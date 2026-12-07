"""C7 open figures: a returned figure stays registered with pyplot; what a loop of plots costs.

Run from the cleverly-tmle clone."""
import warnings, resource, gc
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.datasets import make_longitudinal_survival
from cleverly.longitudinal import LTMLE

frame, _ = make_longitudinal_survival(n=300, seed=0)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    result = LTMLE({"always": 1, "never": 0}, n_folds=1, outcome_learner=LinearRegression(),
                   treatment_learner=LogisticRegression(max_iter=1000),
                   censoring_learner=LogisticRegression(max_iter=1000)).fit(
        frame, outcome=["Y1", "Y2"], treatment=["A1", "A2"], baseline=["W1", "W2"],
        time_varying=[[], ["L2"]], censoring=["C1", "C2"])
fig = result.plot()
print("one LongitudinalResult.plot(): figures registered", plt.get_fignums(), "returned is registered:", fig.number in plt.get_fignums())
plt.close("all")
rss0 = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    for _ in range(60):
        result.plot().savefig("/tmp/audit-X180/loop.png")
print("after 60 plot()+savefig with no close: open figures", len(plt.get_fignums()),
      "| max RSS growth MB", round((resource.getrusage(resource.RUSAGE_SELF).ru_maxrss - rss0) / 1024, 1))
print("warnings:", sorted({f"{w.category.__name__}: {str(w.message)[:80]}" for w in caught}))
plt.close("all")

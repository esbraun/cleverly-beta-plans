"""X181 p02: C3 edge inputs on the point-treatment diagnostic plots.

String and boolean treatment labels, a constant, a duplicated, a boolean, a categorical and a
dotted covariate, 3% treated, weights, multi-arm with string labels. Each plot must draw or
refuse with a documented error; the drawn balance rows must equal covariate_balance's table.
"""
import warnings, traceback
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, ATT, CausalStudy, PointTreatment
import cleverly.plotting as P
from cleverly.plotting import notes
from cleverly.sensitivity import covariate_balance

rng = np.random.default_rng(1)
n = 2000
w1 = rng.normal(size=n); w2 = rng.normal(size=n)
cat = pd.Categorical(rng.choice(["a", "b", "c"], n))
boolc = rng.random(n) < 0.4

def frame(share_logit=0.0, labels=(0, 1)):
    a = rng.binomial(1, expit(share_logit + 0.8 * w1))
    y = w2 + a + 0.5 * w1 + rng.normal(size=n)
    return pd.DataFrame({"Y": y, "A": np.where(a == 1, labels[1], labels[0]), "W1": w1, "W2": w2,
                         "const": 1.0, "dup": w1, "flag": boolc, "cat": cat, "x.dot": w2 * 2})

def fit(df, adj, estimand=None, **kw):
    st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=adj, **kw.pop("design", {})))
    return st.identify(estimand or ATE()).estimate(outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=2000), n_folds=3, random_state=0, q_bounds=(-12.0, 12.0), **kw)

def run(tag, res, plots=("overlap", "balance", "calibration", "influence")):
    for p in plots:
        plt.close("all")
        try:
            with warnings.catch_warnings(record=True) as w:
                warnings.simplefilter("always")
                fig = getattr(P, p)(res)
            print(f"{tag:28s} {p:12s} draws; notes={len(notes(fig))}; warns={sorted({str(x.message)[:90] for x in w})}")
        except Exception as ex:
            tb = traceback.extract_tb(ex.__traceback__)[-1]
            print(f"{tag:28s} {p:12s} {type(ex).__name__}: {str(ex)[:160]} @ {tb.filename.split('src/')[-1]}:{tb.lineno}")

ADJ = ("W1", "W2", "const", "dup", "flag", "cat", "x.dot")
for tag, df, adj in [
    ("int labels all covs", frame(), ADJ),
    ("string labels", frame(labels=("ctl", "trt")), ("W1", "W2")),
    ("bool labels", frame(labels=(False, True)), ("W1", "W2")),
    ("3% treated", frame(share_logit=-3.8), ("W1", "W2", "cat")),
]:
    try:
        res = fit(df, adj)
    except Exception as ex:
        print(f"{tag:28s} FIT {type(ex).__name__}: {str(ex)[:200]}"); continue
    run(tag, res)
    if tag == "int labels all covs":
        tab = covariate_balance(res).to_frame()
        print(tab.head(20).to_string())
        fig = P.balance(res)
        ax = fig.axes[0]
        print("y tick labels:", [t.get_text() for t in ax.get_yticklabels()])
        for line in ax.lines:
            print(" line", line.get_label(), np.round(line.get_xdata(), 4)[:12])
        for c in ax.collections:
            print(" coll", c.get_label(), np.round(c.get_offsets()[:12, 0], 4))
        print(" notes:", notes(fig))

# weighted and ATT
df = frame(); df["wt"] = rng.uniform(0.2, 5, n)
try:
    run("weighted ATE", fit(df, ("W1", "W2"), design={"weights": "wt"}))
except Exception as ex:
    print("weighted FIT", type(ex).__name__, str(ex)[:200])
run("ATT", fit(frame(), ("W1", "W2"), estimand=ATT()))

# three arms with string labels
a3 = rng.choice(["x", "y", "z"], n, p=[.5, .3, .2])
df3 = pd.DataFrame({"Y": w2 + (a3 == "y") + rng.normal(size=n), "A": a3, "W1": w1, "W2": w2})
try:
    st = CausalStudy(df3, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2")))
    r3 = st.identify(ATE(treated="y", control="x")).estimate(outcome_learner=LinearRegression(),
        treatment_learner=LogisticRegression(max_iter=2000), n_folds=3, random_state=0, q_bounds=(-12.0, 12.0))
    run("three arms strings", r3)
except Exception as ex:
    print("three arms FIT", type(ex).__name__, str(ex)[:300])

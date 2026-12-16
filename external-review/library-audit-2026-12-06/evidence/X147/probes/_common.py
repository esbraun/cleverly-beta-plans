"""Shared helpers for X147 probes: a small law, cheap learners, and a case runner."""
import traceback, warnings
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment

def law(n=600, seed=0, p=4):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, p))
    g = 1 / (1 + np.exp(-(0.4 * W[:, 0] - 0.3 * W[:, 1])))
    A = (rng.random(n) < g).astype(float)
    Y = (rng.random(n) < 1 / (1 + np.exp(-(0.5 * A + 0.5 * W[:, 0] - 0.4 * W[:, 2])))).astype(float)
    df = pd.DataFrame(W, columns=[f"W{j+1}" for j in range(p)])
    df["A"], df["Y"] = A, Y
    return df

LEARN = dict(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000))

def fit(frame, design=None, estimand=None, **kw):
    design = design or PointTreatment(outcome="Y", treatment="A", adjustment=("W1", "W2", "W3", "W4"))
    args = dict(LEARN); args.update(dict(random_state=3)); args.update(kw)
    return CausalStudy(frame, design=design).estimate(estimand or ATE(), **args)

def run(label, thunk, ref=None, results=None):
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            out = thunk()
            if hasattr(out, "psi") and not callable(out.psi):
                val = out.psi
            else:
                try:
                    val = out.to_frame()["psi"].tolist() if hasattr(out, "to_frame") else out
                except Exception:
                    val = out
            msg = f"OK  {label}: {val}"
            if ref is not None and val is not None:
                msg += f"  | equal to ref: {np.allclose(np.asarray(val, float), np.asarray(ref, float), rtol=0, atol=1e-12)}"
        except Exception as e:
            msg = f"ERR {label}: {type(e).__name__}: {str(e)[:400]}"
            if not any(k in type(e).__name__ for k in ("Error", "Refusal")) or type(e).__name__ in ("ValueError", "TypeError", "KeyError", "IndexError", "AttributeError", "ZeroDivisionError", "LinAlgError"):
                msg += "\n    RAW: " + traceback.format_exc().strip().splitlines()[-3][:300]
        ws = {f"{x.category.__name__}: {str(x.message)[:120]}" for x in w}
        print(msg)
        for s in sorted(ws):
            print("    warn:", s)
        if results is not None:
            results[label] = msg
    return msg

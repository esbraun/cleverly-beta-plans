"""X163 probe 12: clusters (folds respect clusters, floors, t reference), Markov order, known mechanisms."""
import warnings; warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, LongitudinalTreatment, RegimeContrast
from cleverly.datasets import make_longitudinal
from cleverly.longitudinal import LTMLE
kw = dict(outcome_learner=LogisticRegression(max_iter=1000), pseudo_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=1000), censoring_learner=LogisticRegression(max_iter=1000))
spec = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W1", "W2"], time_varying=[[], ["L2"]], censoring=["C1", "C2"])
K = "ate_regimen[always vs never]"
for J in (100, 39, 20, 8, 5, 3):
    frame, truth = make_longitudinal(n=2000, seed=2, cluster_size=2000 // J)
    for nf in (1, 3):
        try:
            r = LTMLE({"always": 1, "never": 0}, reference="never", n_folds=nf, random_state=0, **kw).fit(frame, **spec, id="id")
            p = r[K]; a = r["ey_regimen[always]"]
            split_ok = True
            if nf > 1:
                fa = pd.Series(r.folds.assignment).groupby(frame["id"].to_numpy()).nunique()
                split_ok = bool((fa == 1).all())
            def desc(q):
                try: return f"{q.psi:.3f} se {q.std_error:.3f} {q.inference} df={q.reference_df} {q.support.label}"
                except Exception as e: return f"{q.psi:.3f} {q.inference} {q.support.label} (no se: {type(e).__name__})"
            print(f"J={J:3d} n_folds={nf}: ate {desc(p)} | always {desc(a)} | folds keep clusters {split_ok}")
        except Exception as e:
            print(f"J={J} n_folds={nf} !! {type(e).__name__}: {str(e)[:200]}")
frame, truth = make_longitudinal(n=3000, seed=2)
st = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2"), markov_order=1))
try:
    r = st.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), n_folds=3, random_state=0, **kw)
    print("markov_order=1 (2 nodes, no-op expected):", r[K].psi, r[K].support.label)
    st0 = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2")))
    r0 = st0.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), n_folds=3, random_state=0, **kw)
    print("  full history:", r0[K].psi)
    stz = CausalStudy(frame, design=LongitudinalTreatment(outcome="Y", treatment=("A1", "A2"), baseline=("W1", "W2"), time_varying=((), ("L2",)), censoring=("C1", "C2"), markov_order=0))
    rz = stz.estimate(RegimeContrast({"always": 1, "never": 0}, reference="never"), n_folds=3, random_state=0, **kw)
    print("  markov_order=0:", rz[K].psi, rz[K].support.label)
except Exception as e:
    print("markov !!", type(e).__name__, str(e)[:300])

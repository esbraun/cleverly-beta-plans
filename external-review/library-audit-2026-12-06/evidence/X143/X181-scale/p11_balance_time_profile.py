"""X181 p11: where balance over time spends its time (cProfile of covariate_balance on an LTMLE fit).
Run from the audit folder with PYTHONPATH set to it: $PY ../../external-review/library-audit-2026-12-06/evidence/X143/X181-scale/p11_balance_time_profile.py [n]"""
import cProfile, pstats, sys, warnings
warnings.simplefilter("ignore")
from harness import data
from harness.learners import l0
from cleverly.longitudinal import LTMLE
from cleverly.sensitivity import covariate_balance
n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
frame, truth = data.make("longitudinal", n=n, p=100)
d = dict(truth.design)
res = LTMLE({"always": 1, "never": 0}, n_folds=2, random_state=0, outcome_learner=l0("classification"), pseudo_learner=l0("regression"),
            treatment_learner=l0("classification"), censoring_learner=l0("classification")).fit(frame, **d)
pr = cProfile.Profile(); pr.enable(); t = covariate_balance(res); pr.disable()
st = pstats.Stats(pr); st.sort_stats("cumulative").print_stats(25)
st.sort_stats("tottime").print_stats(12)
print(type(t).__name__, len(t.to_frame()))

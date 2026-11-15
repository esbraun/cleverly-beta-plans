import sys, time, cProfile, pstats, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, ConditionalContrast, PointTreatment
from cleverly.bases import Linear, Modifiers, BSpline
n = int(sys.argv[1])
rng = np.random.default_rng(721)
w = rng.uniform(-1, 1, (n, 2)); a = rng.binomial(1, 0.5, n)
y = rng.binomial(1, 0.25 + 0.05*w[:,1] + a*(0.15 + 0.05*w[:,0]))
frame = pd.DataFrame({"Y": y, "A": a, "W1": w[:,0], "W2": w[:,1]})
q = ConditionalContrast(Modifiers(["W1"], domains={"W1": (-1, 1)}), model=(BSpline(["W1"], n_interior_knots=8, domains={"W1": (-1, 1)}) if len(sys.argv)>2 else Linear(["W1"])))
eff = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=("W1","W2"))).identify(q)
pr = cProfile.Profile(); t=time.perf_counter(); pr.enable()
fit = eff.estimate(outcome_learner=LogisticRegression(max_iter=1000), treatment_learner=LogisticRegression(max_iter=1000), cross_fit=False, random_state=721)
c = fit.effect_curve()
pr.disable(); print("total", time.perf_counter()-t)
pstats.Stats(pr).sort_stats("cumulative").print_stats(35)

# Review 4 (plan rev 4), T13's opposite-sign witness. Under stopping="scaled_var" the ruled
# solver stops at the first iterate whose every |P_n S_j|*span is within its threshold. This
# counts, over seeded in-sample GLM fits of a mean submodel (n=600, 62 PSU units), how often both
# arm residuals land within 10% of their thresholds (ratio in [0.9, 1]) with opposite signs,
# which is what T13's fixture searches for. Run from the cleverly-tmle checkout:
#   python r4rev_t13.py 300 none   (the default solver)
#   python r4rev_t13.py 300 0.05   (a bounded step, step_search=True)
import sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from sklearn.linear_model import LogisticRegression
from cleverly.fluctuation.iterative import solve_fluctuation, InitialFit
from cleverly.fluctuation.submodel import mean_submodel
from cleverly.fluctuation._score import StopContext, score_columns, rule_contributions, rule_thresholds

seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 300
BOUND = None if len(sys.argv) < 3 or sys.argv[2] == "none" else float(sys.argv[2])
n, J = 600, 62
hit = near_both = 0
ratios = []
for s in range(seeds):
    rng = np.random.default_rng(s)
    units = np.repeat(np.arange(J), int(np.ceil(n / J)))[:n]
    w1 = rng.normal(size=n) + rng.normal(size=J)[units] * 0.5
    a = rng.binomial(1, 1 / (1 + np.exp(-0.4 * w1)))
    y = rng.binomial(1, 1 / (1 + np.exp(-(0.3 * w1 + 0.5 * a - 0.2))))
    g = LogisticRegression().fit(w1[:, None], a).predict_proba(w1[:, None])[:, 1]
    q = LogisticRegression(C=0.05).fit(np.c_[w1, a], y)
    qa = {lv: q.predict_proba(np.c_[w1, np.full(n, lv)])[:, 1] for lv in (0.0, 1.0)}
    init = InitialFit(q.predict_proba(np.c_[w1, a])[:, 1], qa)
    sub = mean_submodel(a.astype(float), g)
    stop = StopContext(units=units, span=1.0)
    fl = solve_fluctuation(y.astype(float), init, sub, np.ones(n), stopping="scaled_var",
                           stop=stop, warn=False, step_bound=BOUND)
    r = np.asarray(fl.score) / np.asarray(fl.thresholds)
    ratios.append(np.abs(r))
    if np.all(np.abs(r) >= 0.9) and np.sign(r[0]) != np.sign(r[1]):
        hit += 1
    if np.all(np.abs(r) >= 0.9):
        near_both += 1
ratios = np.array(ratios)
print(f"step_bound {BOUND} seeds {seeds}: both |ratio|>=0.9 {near_both}; and opposite signs {hit}")
print("median |ratio| per column", np.round(np.median(ratios, axis=0), 4),
      "max", np.round(ratios.max(axis=0), 4), "share any col >=0.9",
      np.round(np.mean(ratios.max(axis=1) >= 0.9), 4))

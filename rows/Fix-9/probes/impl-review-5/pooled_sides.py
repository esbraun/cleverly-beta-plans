"""A randomized policy at a longitudinal node pools its branches into one step set
(_node_steps), so rule (a)'s sides are pooled too.  Emulate a 50/50 up/down randomizer
(Shift(+1), Shift(-1)) on law G with the top dose moved 1.5 past the next (W11b's draw), with
the classifier route's machinery: pooled sides (shipped), per-branch sides, and open sides."""
import warnings
warnings.simplefilter("ignore")
import numpy as np
import cleverly.interventions.policy as pm
from cleverly.interventions import Shift
from cleverly.learners.crossfit import make_folds
from cleverly.learners.density_ratio import classifier_ratio
from tests import mtp_density_tails_law as law
from tests.unit.test_classifier_policy_steps import Logit
up = pm.policy_branches(Shift(1.0, cap=None))[0][1]
down = pm.policy_branches(Shift(-1.0, cap=None))[0][1]
res = {"pooled": [], "per_branch": [], "open": []}
for draw in range(10):
    frame = law.draw("G", 400, 9400 * 400 + draw)
    top = int(np.argmax(frame["A"].to_numpy()))
    frame.loc[frame.index[top], "A"] = np.sort(frame["A"].to_numpy())[-2] + 1.5
    w1, w2, a, _ = law.columns(frame)
    n = a.size
    g = lambda v: law.pdf("G", v, w1, w2)
    r0 = 0.5 * g(a - 1) / g(a) + 0.5 * g(a + 1) / g(a)
    H = frame[["W1", "W2"]].to_numpy()
    src = lambda: frame[["W1", "W2"]]
    pooled = pm._policy_steps([[up, down]], src, n, None, a)
    s_up = pm._policy_steps([[up]], src, n, None, a)
    s_dn = pm._policy_steps([[down]], src, n, None, a)
    per = lambda d, r, f, t: np.column_stack([s_up(d, r, f, t), s_dn(d, r, f, t)])
    inf = (np.full(n, -np.inf), np.full(n, np.inf))
    opened = pm._policy_steps([[up, down]], src, n, inf, a)
    for name, steps in (("pooled", pooled), ("per_branch", per), ("open", opened)):
        (rn,) = classifier_ratio(Logit(), H, a, ((0.5, a + 1.0), (0.5, a - 1.0)), np.ones(n),
                                 make_folds(n, 5, random_state=0), evaluate_at=[a], steps=steps)
        res[name].append(round(float(rn[top] / r0[top]), 3))
for k, v in res.items():
    print(f"{k:10s} r_n/r0 at the held-out maximum: {v}")

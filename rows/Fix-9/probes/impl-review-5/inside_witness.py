"""Piecewise: Shift(-1) below 0, Shift(+1) from 0, on law G with W11b's moved maximum.  Only the
up piece's images can pass a side, and none does in training; reading the down piece's formula at
rows outside its piece passes the top.  r_n/r0 at the held-out maximum, 5 draws."""
import warnings
warnings.simplefilter("ignore")
import numpy as np
from cleverly.data import CausalData
from cleverly.interventions import Piecewise, Shift
from cleverly.interventions.policy import PolicySet
from cleverly.learners.crossfit import make_folds
from tests import mtp_density_tails_law as law
from tests.unit.test_classifier_policy_steps import Logit
pol = Piecewise(pieces=((-np.inf, 0.0, Shift(-1.0, cap=None)), (0.0, np.inf, Shift(1.0, cap=None))))
out = []
for draw in range(5):
    frame = law.draw("G", 400, 9400 * 400 + draw)
    top = int(np.argmax(frame["A"].to_numpy()))
    frame.loc[frame.index[top], "A"] = np.sort(frame["A"].to_numpy())[-2] + 1.5
    w1, w2, a, _ = law.columns(frame)
    r0 = law.pdf("G", a[top] - 1, w1[top], w2[top]) / law.pdf("G", a[top], w1[top], w2[top])
    data = CausalData.from_frame(frame, outcome="Y", treatment="A", covariates=["W1", "W2"], treatment_kind="continuous")
    rn = PolicySet.evaluate_by_classifier((pol,), data, Logit(), make_folds(400, 5, random_state=0)).ratio[top, 0]
    out.append(round(float(rn / r0), 3))
print("r_n/r0 at the held-out maximum", out)

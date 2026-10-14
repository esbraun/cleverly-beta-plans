import sys; sys.path.insert(0, __import__("os").path.dirname(__file__))
import numpy as np
from scipy.special import expit
import x58_quad as Q
from tests.studies import oat_per_arm_laws as laws
L = laws.BINARY_NULL
g = lambda W: L.mechanism(W[:, 0], W[:, 2])[:, 1]
q = lambda a, W: np.where(a == 1, L.outcome_probability(1, W[:, 0], W[:, 1]), L.outcome_probability(0, W[:, 0], W[:, 1]))
Q.report("binary_sharp_null", g, q)
gA = lambda W: expit(0.5 * W[:, 0] + 1.6 * W[:, 2])
qA = lambda a, W: expit(np.where(a == 1, 0.4, -0.3) + 0.8 * W[:, 0] + 0.6 * W[:, 1])
Q.report("aligned active (same index, shifted)", gA, qA)
# no-interaction design on aligned law: drop A x W terms? emulate via design without A main effect

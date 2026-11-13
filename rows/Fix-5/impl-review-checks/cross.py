import numpy as np
from tests.unit import test_policy_variance as T
r = T.option_fit()
c = r[T.UP].policy.covariance
np.set_printoptions(precision=6)
print(c.names); print(c.matrix * T.N)
d = r.contrast(lambda x: x[0]-x[1], [T.UP, T.DOWN])
print("up-down", d.variance_source, d.policy.influence_variance*T.N, d.policy.policy_variance*T.N)

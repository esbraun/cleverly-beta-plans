import numpy as np
from tests.studies import mtp_boundaries_properties as P
from tests.studies import mtp_boundaries_common as common
frame = common.sample_b(2000, 7_123_456)
a = P.necessity_fit("jacobian_necessity", frame, control=False)
b = P.necessity_fit("jacobian_necessity", frame, control=True)
ra = a.fits["p3"].node_ratio; rb = b.fits["p3"].node_ratio
q = rb / ra
print("node ratio control/declared quantiles per node:")
for t in range(2):
    print(t+1, np.round(np.nanquantile(q[:, t], [0.01, .1, .5, .9, .99]), 3), "mean ratio decl", ra[:,t].mean().round(3), "ctl", rb[:,t].mean().round(3))
cum = np.prod(q, axis=1)
print("cumulative factor: mean %.3f sd %.3f cv %.3f" % (cum.mean(), cum.std(), cum.std()/cum.mean()))
name = P.estimand("p3")
print("estimates", a[name].psi, b[name].psi, "SE", a[name].std_error)

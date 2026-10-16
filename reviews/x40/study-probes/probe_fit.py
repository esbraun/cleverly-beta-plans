import time, warnings
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import mtp_pricing_common as c
from tests.studies import canonical_mtp_pricing as s
f = c.sample(2000, 3, 2)
t=time.perf_counter(); r = s.fit(f, 2); print("fit s", time.perf_counter()-t)
for lab in ("up","down"):
    nr = r.fits[lab].node_ratio
    gap = np.zeros(len(f))
    for t_ in (1,2):
        l=f[f"L{t_}"].to_numpy(); a=f[f"A{t_}"].to_numpy()
        exact = c.ratio(lab, a, c.price_mean(f["W1"].to_numpy(), l, gap), l)
        print(lab, t_, np.max(np.abs(nr[:, t_-1]-exact)), nr[:, t_-1].mean())
        gap = a - c.centre(l)
for name in s.names():
    e=r[name]; print(name, e.psi, e.std_error)
print(s.truth_of(2))
cols = s.pairing_columns(r, f, 2); print(sorted(cols)[:4], len(cols))

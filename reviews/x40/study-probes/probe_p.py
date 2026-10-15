import time, warnings
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import mtp_pricing_common as c
t=time.perf_counter()
for lab in c.LABELS:
    print(lab, c.quadrature_truth(lab), c.quadrature_truth(lab, True))
print("quad s", time.perf_counter()-t)
t=time.perf_counter()
mc = c.monte_carlo_truth(2, draws=2_000_000)
print({k: v for k, v in mc.items()}, "mc s", time.perf_counter()-t)
f = c.sample(1_000_000, 5, 5)
for t_ in range(1, 6):
    l = f[f"L{t_}"].to_numpy(); a = f[f"A{t_}"].to_numpy()
    print(t_, "up bind", np.mean(a >= c.upper(l)/c.UP), "down bind", np.mean(a < c.lower(l)/c.DOWN))
# cumulative ratio at tau5 under up
cum = np.ones(len(f)); gap = np.zeros(len(f))
for t_ in range(1, 6):
    l = f[f"L{t_}"].to_numpy(); a = f[f"A{t_}"].to_numpy()
    lp = f[f"L{t_-1}"].to_numpy() if t_>1 else np.zeros(len(f))
    mean = c.price_mean(f["W1"].to_numpy(), l, gap)
    cum *= c.ratio("up", a, mean, l)
    gap = a - c.centre(l)
    print(t_, "cum mean", cum.mean(), np.quantile(cum, [0.5, 0.9, 0.99, 0.999]), cum.max())

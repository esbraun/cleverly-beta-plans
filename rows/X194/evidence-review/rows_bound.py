"""The bound on a cluster bootstrap's rows against the largest of many real samples."""
import numpy as np
from cleverly.estimators._memory import _resampled_rows
from cluster_boot_sizes import sites, households
for name, s in {"100 sites": sites(50000,100,1.), "200 sites": sites(200000,200,1.), "1000 sites": sites(500000,1000,1.2), "households": households(100000),
                "equal": np.full(50, 10), "one of 510": np.r_[510, np.full(49, 10)], "20 and 10": np.r_[20, np.full(49, 10)], "one of 4500": np.r_[4500, np.full(150, 10)], "2 clusters": np.array([5, 50])}.items():
    r = np.random.default_rng(0); J = s.size; n = s.sum()
    d = max(s[r.integers(J, size=J)].sum() for _ in range(20000 if J < 5000 else 300))
    print(f"{name:12s} n {n} worst {J*s.max()/n:.2f}n bound {_resampled_rows(s, 500)/n:.2f}n largest seen {d/n:.2f}n")

"""P15: refute checkpoint keys a pandas Series argument by its repr (X178 lead)."""
import numpy as np, pandas as pd
from cleverly.validation._refute_checkpoint import config_key
rng = np.random.default_rng(0)
a = pd.Series(rng.normal(size=1000), name="nco")
b = a.copy(); b.iloc[100:900] += 5.0
print("series keys equal:", config_key(a) == config_key(b))
print("array keys equal:", config_key(a.to_numpy()) == config_key(b.to_numpy()))
fa, fb = a.to_frame(), b.to_frame()
print("frame keys equal:", config_key(fa) == config_key(fb))

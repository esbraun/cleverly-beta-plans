import numpy as np, pandas as pd, pytest, warnings; warnings.simplefilter("ignore")
from sklearn.linear_model import LogisticRegression
import tests.unit.test_omitted_variable_plugin_refusals as T
import cleverly.sensitivity._mechanism_stack as ms
import stream3 as stream2
rng = np.random.default_rng(0); n = 200
x = rng.normal(size=n); x = np.sign(x) * (np.abs(x) + 1.0); z = rng.normal(size=n)
arm = (x > 0).astype(float)
frame = pd.DataFrame({"Y": 0.5*arm+0.3*z+0.5*rng.normal(size=n), "A": arm, "X": 1000.0*x, "Z": z})
res = T.fit_binary(LogisticRegression(C=1e12, max_iter=10000, tol=1e-14), frame, g_bounds=(0.01, 0.99))
print("main", T.bound_of(res).limit_refusal.text[-200:])
with pytest.MonkeyPatch.context() as p:
    stream2.install(p)
    print("head", T.bound_of(res).limit_refusal.text[-200:])

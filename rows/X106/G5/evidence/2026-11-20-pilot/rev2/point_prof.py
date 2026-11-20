import cProfile, pstats, sys, time, io, tracemalloc
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly import validation as val
n = int(sys.argv[2]); case = sys.argv[1]
import platform, scipy, sklearn, cleverly
print("argv", sys.argv, "env", platform.python_version(), np.__version__, scipy.__version__, sklearn.__version__, cleverly.__file__)
rng = np.random.default_rng(4715)
w = rng.normal(size=(n, 6)); a = rng.binomial(1, expit(0.3*w[:,0]-0.2*w[:,1]))
cont = case in ("simulated","plasmode","noise","negctl","bme","dummy")
y = 0.4*a + 0.3*w[:,0] + rng.normal(size=n)
frame = pd.DataFrame(dict(Y=y, A=a, **{f"W{j}": w[:,j] for j in range(6)}))
frame["NC"] = 0.3*w[:,0] + rng.normal(size=n)
fitted = CausalStudy(frame, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f"W{j}" for j in range(6)))).identify(ATE()).estimate(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(max_iter=200), cross_fit=case not in ('simulated','dummy','plasmode'), n_folds=2, simultaneous=False, random_state=4715, q_bounds=None if case in ('simulated','dummy','plasmode') else (-20.0, 20.0))
res = fitted
kw = dict(n_replicates=int(sys.argv[3]) if len(sys.argv)>3 else 2)
if case == "noise": kw["tests"]=["random_common_cause"]
elif case == "negctl": kw = dict(tests=["negative_control_outcome"], negative_control_outcome=frame["NC"].to_numpy())
elif case == "simulated": kw["tests"]=["simulated_outcome"]
elif case == "dummy": kw["tests"]=["dummy_outcome"]
elif case == "plasmode": kw["tests"]=["plasmode"]
elif case == "bme": kw.update(tests=["bootstrap_measurement_error"], bootstrap_measurement_error=val.BootstrapMeasurementError(variables=("W0",), numeric_noise=val.RelativeGaussianNoise(0.1)))
pr = cProfile.Profile(); t=time.perf_counter(); pr.enable()
out = res.diagnostics.refute(**kw)
pr.disable(); print("wall", time.perf_counter()-t)
s = io.StringIO(); st=pstats.Stats(pr, stream=s); st.sort_stats("cumulative").print_stats(120); st.print_callees("draw|<lambda>|sample|replacement"); print(s.getvalue())

"""Each repaired count is main's count of the same model, or no count. MAIN is main's _design_width.py."""
import collections, importlib.util, itertools, sys
import cleverly
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import *
from sklearn.linear_model import LinearRegression
from cleverly.learners import GLM, SuperLearner
from cleverly import _design_width as new
spec = importlib.util.spec_from_file_location("cleverly._design_width_main", sys.argv[1]); old = importlib.util.module_from_spec(spec); sys.modules[spec.name] = old; spec.loader.exec_module(old)
PF = PolynomialFeatures
parts = [PF(d, interaction_only=i, include_bias=False) for d in (1, 2, (0, 2), (2, 2), (2, 3)) for i in (True, False)]
parts += [StandardScaler(), MinMaxScaler(), PowerTransformer(), QuantileTransformer(), SplineTransformer(n_knots=3), SplineTransformer(include_bias=False)]
seen = collections.Counter()
for k in range(4):
    for steps in itertools.product(parts, repeat=k):
        for last in (LinearRegression(), GLM(interactions=2)) if k < 3 else (LinearRegression(),):
            for t, ind in ((0, False), (1, True), (3, True), (2, False)):
                m = make_pipeline(*steps, last); a = old._countable(m, t + 2, t, indicators=ind); b = new._countable(m, t + 2, t, indicators=ind)
                seen["same" if a == b else "no count now" if b == float("inf") else "OTHER"] += 1
print(dict(seen))

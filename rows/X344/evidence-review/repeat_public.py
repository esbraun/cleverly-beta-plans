"""The review's cases through public fits: recorded count and the scope of the row."""
import warnings; warnings.filterwarnings("ignore")
from dataclasses import replace
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures as PF, QuantileTransformer, StandardScaler
import tests.unit.test_model_columns as m
B = lambda d: PF(d, interaction_only=True, include_bias=False)
lr = lambda: LogisticRegression(C=1e8, max_iter=3000)
fit = m._panel_fit({"n_folds": 10, "censoring_learner": make_pipeline(B(1), B((2, 3)), StandardScaler(), LogisticRegression(max_iter=500))})
read = m.path_calibration_configuration(fit, m.survival_diagnostics._path_clocks(fit)["censoring"], step=False)
(row,) = [r for r in m.VERDICT_EVIDENCE if (r.instrument, r.rule) == ("path_pit", "censoring") and r.scope.methods == {"LTMLE"}]
print("panel", fit.config.censoring_columns, "covered at 284,000 rows:", row.scope.covers(replace(read, n=284_000, covariates_per_row=7 / 284_000)))
rng = np.random.default_rng(344); old = m._dose_frame
for name, n, steps in (("degree 2", 2000, [B(2)]), ("exactly 2", 2000, [B((2, 2))]), ("exactly 3", 3000, [B((3, 3))]), ("exactly 4", 2000, [B((4, 4))]),
                       ("2 then quantile", 2000, [B(2), QuantileTransformer(n_quantiles=100)])):
    f = old(4, n); f[["W0", "W1"]] = rng.normal(size=(n, 2)); m._dose_frame = lambda *_: f
    m._logistic = (lambda k: lambda d: make_pipeline(*steps, lr()) if d == 9 else lr())(0)
    r = m._dose_fit(4, 9, 1, density_bins=4); b = m.omitted_variable_bounds(r, "ey_policy[+1]", cf_y=.3, cf_d=.2, level=.95)
    print("dose", name, n, r.config.fitted_columns, "licensed", b.limit_reading.licensed, float(b.ci_lower).hex(), float(b.ci_upper).hex())

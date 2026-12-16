"""X166 p12 (P22): a diagnostic mechanism under separation on a g-computation fit.

A2 = 1 exactly when L2 > 0, so the node-2 treatment GLM separates. The doc (sequential-baselines.md,
"A mechanism that cannot fit") says the fit warns PositivityWarning and the diagnostics report nan.
"""
import warnings

from _common import COLS, frame, make

data, _ = frame(2000, 0)
sep = data.copy()
m = sep["A2"].notna()
sep.loc[m, "A2"] = (sep.loc[m, "L2"] > 0).astype(float)
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    r = make("gcomp").fit(sep, **COLS)
print("warnings:", sorted({type(w.message).__name__ for w in caught}))
print(r.to_frame()[["estimand", "psi", "std_err"]].to_string())
s = r.diagnostics.support().to_frame()
s = s.to_pandas() if hasattr(s, "to_pandas") else s
print(s.to_string())

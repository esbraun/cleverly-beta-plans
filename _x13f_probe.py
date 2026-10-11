import sys
import warnings

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.unit.test_event_free_node import _data, _estimator  # noqa: E402

with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    result = _estimator(n_folds=1).fit(_data())
print([f"{w.category.__name__}: {str(w.message)[:160]}" for w in caught])
print(result.summary())
print(result.curve().to_string())
print(result.to_frame().iloc[:, :8].to_string())
r = result.rmst("control", 3, versus="treated")
print("rmst", r.inference, r.psi)
print("bands", None if result.bands is None else list(result.bands.estimands) if hasattr(result.bands, "estimands") else result.bands)
print(result.inference_status)

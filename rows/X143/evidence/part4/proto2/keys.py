"""Refusal key and correction of every estimand key of a pickled fit, on the rev-2 prototype."""
import pickle, sys, time, warnings
warnings.simplefilter("ignore")
import pytest
import cleverly.sensitivity.omitted_variable as ov
import stream2
with open(sys.argv[1], "rb") as fh:
    res = pickle.load(fh)
for key in sys.argv[2].split(","):
    with pytest.MonkeyPatch.context() as patch:
        stream2.install(patch)
        t0 = time.perf_counter()
        e = ov.sensitivity_elements(res, key, nu2_estimator="plugin")
    print(f"{key:18s} refusal {getattr(e.limit_refusal, 'key', None)} correction {e.nu2_correction} {time.perf_counter()-t0:.2f}s", flush=True)

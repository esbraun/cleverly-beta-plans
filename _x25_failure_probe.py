"""X25 Study B failure-only probe: 2,000 draws per cell, failures only, no estimates."""
import json, time, warnings
import cleverly
assert "beta-x25" in cleverly.__file__, cleverly.__file__
from tests.studies import few_cluster_crossfit_properties as P
from tests.studies import few_cluster_crossfit_ltmle as B
warnings.simplefilter("ignore")
t = time.time()
counts = P.failure_probe(B.FAILURE_PROBE_DRAWS, n_jobs=1)
print(json.dumps(counts), f"{time.time()-t:.0f}s", flush=True)

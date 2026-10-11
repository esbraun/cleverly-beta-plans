"""X25 review remediation: (#3) failure-only probe of Study B streams 2,000-3,999 per cell and
the 1,000 primary streams; (#4) control design power on a design-labelled stream (300 draws per
cell), recording only SE ratios. Single process."""

import json
import time
import warnings

import numpy as np

import cleverly

assert "beta-x25" in cleverly.__file__, cleverly.__file__
from cleverly.inference import influence_variance  # noqa: E402
from tests.studies import few_cluster_crossfit_ltmle as B  # noqa: E402
from tests.studies import few_cluster_crossfit_properties as P  # noqa: E402
from tests.studies.evidence.seeds import stream_seed  # noqa: E402

warnings.simplefilter("ignore")
t0 = time.time()
out: dict = {"property_failures_2000_3999": {}, "primary_failures": 0, "design": {}}
for sizes in B.SIZE_LAWS:
    for clusters in B.CLUSTER_COUNTS:
        failures = 0
        for r in range(2000, 4000):
            failures += int(P._probe_one((sizes, clusters, r, 4000)))
        out["property_failures_2000_3999"][f"{sizes}/J{clusters}"] = failures
        print(sizes, clusters, failures, f"{time.time() - t0:.0f}s", flush=True)
for r in range(B.PRIMARY_REPLICATES):
    try:
        frame, _ = B.draw_scenario(B.SCENARIO, B.PRIMARY_N, r)
        result = B.fit_cleverly(frame)
        if not all(np.isfinite(e.psi) and np.isfinite(e.plugin_std_error) for e in result.estimates.values()):
            out["primary_failures"] += 1
    except Exception:
        out["primary_failures"] += 1
print("primary", out["primary_failures"], f"{time.time() - t0:.0f}s", flush=True)
for sizes in B.SIZE_LAWS:
    for clusters in B.CLUSTER_COUNTS:
        psi, cl, iid = [], [], []
        for i in range(300):
            frame, _ = B.draw(sizes, clusters, stream_seed(B.STUDY, "design", f"{sizes}/J{clusters}", i))
            e = B.fit_cleverly(frame)[B.TARGET]
            psi.append(e.psi)
            cl.append(e.plugin_std_error)
            iid.append(float(np.sqrt(influence_variance(e.influence_curve))))
        sd = float(np.std(psi, ddof=1))
        out["design"][f"{sizes}/J{clusters}"] = {
            "cluster_se_over_sd": round(float(np.mean(cl)) / sd, 4),
            "iid_se_over_sd": round(float(np.mean(iid)) / sd, 4),
        }
        print(sizes, clusters, out["design"][f"{sizes}/J{clusters}"], flush=True)
print(json.dumps(out), f"{time.time() - t0:.0f}s", flush=True)

"""Probe: cross-fitted clustered LTMLE at few clusters, shipped code."""
import sys, time, warnings, collections
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import few_cluster_crossfit_properties as P
from cleverly._inference_status import supplies_inference
sizes, J, R = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
count = collections.Counter(); cover = 0; shown = 0; t0 = time.time()
ses = []; psis = []
for r in range(R):
    drawn = P.draw(sizes, J, 9_200_000 + 1000 * J + r)
    try:
        est, truth = P.fit_drawn(drawn)
    except Exception as exc:  # noqa: BLE001
        count["raise:" + type(exc).__name__ + ":" + str(exc)[:90]] += 1
        continue
    count[str(est.inference)] += 1
    psis.append(est.psi)
    if supplies_inference(est.inference):
        lo, hi = est.ci; shown += 1; cover += int(lo <= truth <= hi); ses.append(est.std_error)
print(sizes, J, R, f"{time.time()-t0:.0f}s", "shown", shown, "cover", cover / max(shown, 1),
      "meanSE/SD", np.mean(ses) / np.std(psis) if ses else None)
for k, v in sorted(count.items()):
    print("  ", k, v)

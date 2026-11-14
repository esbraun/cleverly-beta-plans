"""Probe: what each few-cluster fit does at J = 4..9 under the shipped code."""
import sys, time, warnings, collections
import numpy as np
warnings.simplefilter("ignore")
from tests.studies import clustered_few_cluster_properties as P
from cleverly._inference_status import supplies_inference

sizes, J, R, start = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
fits = sys.argv[5].split(",")
count = collections.Counter()
cover = collections.Counter()
t0 = time.time()
for r in range(start, start + R):
    frame = P.draw(sizes, J, 9_100_000 + 1000 * J + r)
    for fit in fits:
        try:
            est = P.fit_estimate(fit, frame, J)
        except Exception as exc:  # noqa: BLE001
            count[(fit, "raise:" + type(exc).__name__ + ":" + str(exc)[:70])] += 1
            continue
        status = str(est.inference)
        count[(fit, status)] += 1
        if supplies_inference(est.inference) and np.isfinite(est.plugin_std_error):
            truth = P.SizeLaw(f"{sizes}/J{J}").truth()["ate"]
            lo, hi = est.ci
            cover[fit] += int(lo <= truth <= hi)
print(sizes, J, R, f"{time.time()-t0:.0f}s")
print("   cover", dict(cover))
for k, v in sorted(count.items()):
    print("  ", k, v)

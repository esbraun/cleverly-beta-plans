import time, warnings, resource
import numpy as np
from tests.studies import canonical_mtp_boundaries as s
from tests.studies import mtp_boundaries_common as c
for scen in s.SCENARIOS:
    frame, truth = s.draw_scenario(scen, 2000, 0)
    t=time.time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = s.fit_scenario(frame, scen)
    dt=time.time()-t
    print(scen, f"{dt:.1f}s", [str(x.message)[:120] for x in w][:3])
    for name in s.ESTIMANDS[scen]:
        e=r[name]; print("  ", name, round(e.psi-truth[name],4), round(e.std_error,4))
    cols = s.pairing_columns(r, frame, scen)
    print("  pairing", len(cols))
print("maxrss GB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)

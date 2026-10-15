import time, resource
from tests.studies import mtp_boundaries_properties as p
for family, label, n, _ in p.FIT_SETS:
    t=time.time()
    rows = p.fit_set_rows(family, label, 0, n, 1)
    dt=time.time()-t
    print(family, label, f"{dt:.2f}s", [(r["cell"], round(r["estimate"]-r["truth"],4), round(r["std_error"],4)) for r in rows], flush=True)
print("maxrss GB", resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)

import json, resource, time
from tests.studies import canonical_mtp_boundaries as study
from tests.studies import mtp_boundaries_properties as props

out = {}
t = time.perf_counter(); study.draw_and_fit(replicates=1, n=study.PRIMARY_N, n_jobs=1)
out["primary_cold"] = time.perf_counter() - t
t = time.perf_counter(); study.draw_and_fit(replicates=1, n=study.PRIMARY_N, n_jobs=1)
out["primary_warm_per_replicate"] = time.perf_counter() - t
for family, label, n, req in props.FIT_SETS:
    props.fit_set_rows(family, label, 0, n, req)
    t = time.perf_counter(); props.fit_set_rows(family, label, 1, n, req)
    out[f"{family}/{label}"] = time.perf_counter() - t
out["peak_gib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
print(json.dumps(out, indent=1))

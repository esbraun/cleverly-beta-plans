import json, resource, sys, time, warnings
warnings.simplefilter("ignore")
from tests.studies import canonical_mtp_pricing as study
from tests.studies import mtp_pricing_properties as props
from tests.studies import canonical_mtp_tuning as tstudy
from tests.studies import mtp_tuning_properties as tprops

def peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20

which = sys.argv[1]
out = {}
def log(k, v):
    out[k] = v; print(k, v, f"peak {peak():.2f}", flush=True)
if which == "pricing":
    t = time.perf_counter(); study.draw_and_fit(replicates=1, n=2000, n_jobs=1); log("primary_cold", time.perf_counter() - t)
    t = time.perf_counter(); study.draw_and_fit(replicates=1, n=2000, n_jobs=1); log("primary_warm", time.perf_counter() - t)
    for family, label, n, req in props.FIT_SETS:
        t = time.perf_counter(); rows = props.fit_set_rows(family, label, 0, n, req); first = time.perf_counter() - t
        t = time.perf_counter(); rows = props.fit_set_rows(family, label, 1, n, req)
        log(f"{family}/{label}", (round(first, 2), round(time.perf_counter() - t, 2), [(r["cell"], round(r["estimate"] - r["truth"], 4), round(r["std_error"], 4)) for r in rows]))
    for name in props.common.CLASSIFIER_CANDIDATES:
        t = time.perf_counter(); rows = props.fit_set_rows("interval_calibration", "up_learned_classifier_tau3", 1, 2000, 1, classifier_name=name)
        log(f"candidate/{name}/tau3", round(time.perf_counter() - t, 2))
    t = time.perf_counter(); props._default_density_row(0, 2000, 1); log("default_density", round(time.perf_counter() - t, 2))
else:
    t = time.perf_counter(); tstudy.draw_and_fit(replicates=1, n=2000, n_jobs=1); log("primary_cold", time.perf_counter() - t)
    t = time.perf_counter(); tstudy.draw_and_fit(replicates=1, n=2000, n_jobs=1); log("primary_warm", time.perf_counter() - t)
    for family, label, n, req in tprops.FIT_SETS:
        t = time.perf_counter(); rows = tprops.fit_set_rows(family, label, 0, n, req); first = time.perf_counter() - t
        t = time.perf_counter(); rows = tprops.fit_set_rows(family, label, 1, n, req)
        log(f"{family}/{label}", (round(first, 2), round(time.perf_counter() - t, 2), [(r["cell"], round(r["estimate"] - r["truth"], 4), round(r["std_error"], 4)) for r in rows]))
print(json.dumps(out, default=str))

import resource, time, warnings
warnings.simplefilter("ignore")
from tests.studies import mtp_pricing_properties as props
def peak(): return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
for r in (0, 1):
    t = time.perf_counter(); rows = props.fit_set_rows("pairs", "split_tau3", r, 2000, 1)
    print("split_tau3", r, round(time.perf_counter() - t, 2), [(x["cell"], round(x["estimate"] - x["truth"], 4), round(x["std_error"], 4)) for x in rows], f"peak {peak():.2f}", flush=True)
for name in props.common.CLASSIFIER_CANDIDATES:
    for r in (0, 1):
        t = time.perf_counter(); props.fit_set_rows("interval_calibration", "up_learned_classifier_tau3", r, 2000, 1, classifier_name=name)
    print("candidate", name, round(time.perf_counter() - t, 2), flush=True)
t = time.perf_counter(); row = props._default_density_row(0, 2000, 1); print("default_density", round(time.perf_counter() - t, 2), row["estimate"] - row["truth"], row["std_error"], f"peak {peak():.2f}", flush=True)

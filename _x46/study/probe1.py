import os
import sys
import time
import warnings

for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[v] = "1"
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies import longitudinal_repeated_crossfit as s  # noqa: E402

print("M_STAR", s.M_STAR, s.M_TRUTH, flush=True)
print("D", s.D_TRUTH, flush=True)
for scen, n in (
    ("law_d_ltmle", 8000),
    ("law_d_sdr", 8000),
    ("law_s", 8000),
    ("law_c", 8000),
    ("law_m", 8000),
    ("law_i", 40000),
):
    t0 = time.process_time()
    frame = s.sample(s.SCENARIO_LAW[scen], n, 123)
    t1 = time.process_time()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        r = s.fit_scenario(scen, frame, simultaneous=True)
    cpu = time.process_time() - t1
    est = s.estimates(scen, r)
    print(scen, n, f"sample {t1 - t0:.2f}s fit {cpu:.2f}s", r.n_repeats, r.inference_status,
          "warn", {x.category.__name__ for x in w}, flush=True)
    for k, e in est.items():
        print("   ", k, round(e.psi, 5), round(e.std_error, 5), e.scale, flush=True)
    sb = r.simultaneous
    print("   band", None if sb is None else (round(sb.critical_value, 4), sorted(sb.bands)), flush=True)

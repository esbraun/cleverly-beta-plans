import time, warnings, sys
warnings.simplefilter("ignore")
from tests.studies import point_survival_hazard_properties as H, point_survival_curve_properties as C, point_survival_curve_crossfit_properties as X
from tests.studies import canonical_point_survival_hazard as h, canonical_point_survival_curve as c, canonical_point_survival_curve_crossfit as x
REPS = 6
total = {}
for name, mod, fn in (("H", H, H.fit_set_rows), ("C", C, C.fit_set_rows), ("X", X, X.fit_set_rows)):
    hours = 0.0
    for fs in mod.FIT_SETS:
        family, stream, conf, n, reps, label = fs
        t = time.process_time()
        for r in range(10_000, 10_000 + REPS):
            fn((family, stream, conf, r, n, reps, label))
        per = (time.process_time() - t) / REPS
        hours += per * reps / 3600
        print(name, family, stream, f"{per:.2f}s/fit", f"{per*reps/3600:.2f} h", flush=True)
    total[name] = hours
# primaries
t = time.process_time(); h.draw_and_fit(replicates=REPS, n=2000, n_jobs=1); per = (time.process_time()-t)/REPS
total["H"] += per*1600/3600; print("H primary", per)
t = time.process_time(); c.draw_and_fit(replicates=REPS, n=2000, n_jobs=1); per = (time.process_time()-t)/REPS
total["C"] += per*1600/3600; print("C primary", per)
t = time.process_time(); x.draw_and_fit(replicates=REPS, n=2000, n_jobs=1); per = (time.process_time()-t)/REPS
total["X"] += per*1600/3600; print("X primary", per)
print({k: (round(v, 2), round(v*1.25, 2)) for k, v in total.items()})

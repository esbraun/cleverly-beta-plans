"""Read both estimates as they are built in one fit. Run with Python -B."""
import sys
import warnings
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes" / "B5"))
from journey import DAYS, SEED, patients, study, target
import cleverly.survival.result as result

seconds = (604800, 1209600, 1209601, 2419200)
frame = patients(2000)
data = frame.assign(time=frame.time.replace(dict(zip((*DAYS, 35), (*seconds, 3024000)))))
original = result.make_estimate
built = []


def observe(*args, **kwargs):
    estimate = original(*args, **kwargs)
    if args[0].startswith("cif_regimen[treated, relapse @"):
        built.append((args[0], estimate))
    return estimate


with warnings.catch_warnings(record=True) as log, patch.object(result, "make_estimate", observe):
    warnings.simplefilter("always")
    fit = study(data).estimate(target(seconds[1:3]), cross_fit=False, random_state=SEED)
    print("fit horizons", fit.horizons)
    for time, (key, estimate) in zip(fit.horizons, built, strict=True):
        rows = fit.curve(times=(time,))
        row = rows[(rows.arm == "treated") & (rows.cause == "relapse")].iloc[0]
        print(time, key)
        print("expected", estimate.psi, estimate.ci, estimate.support.label)
        print("observed", row.psi, (row.ci_lower, row.ci_upper), row.support)
        print("lookup returns this object", fit[key] is estimate)
    print("warnings", [str(w.message) for w in log])

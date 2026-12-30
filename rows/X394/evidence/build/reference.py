from pathlib import Path
import sys, warnings, cleverly

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "probes"))
from reproduce import make, f, cols, name

print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
warnings.simplefilter("ignore")
for label, restricted in ((name, (2,)), ("switch vs usual", (2,)), (name, ())):
    try:
        fit = make(label, restricted_horizons=restricted).fit(f, **cols)
    except cleverly.exceptions.DataError as err:
        print(err)
        continue
    print(label, restricted, len(fit.restricted_index))
    for method in (fit.rmst, fit.rmtl):
        x = method(label, 2)
        y = method("always", 2, versus="never")
        for role, est in (("level", x), ("difference", y), ("stored", fit.estimates.get(x.name))):
            if est is not None:
                print(
                    role, est.name, est.psi, est.std_error, est.ci, est.support.label, est.inference
                )

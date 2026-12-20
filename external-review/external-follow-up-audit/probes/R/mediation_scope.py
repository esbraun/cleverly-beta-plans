"""Three fixed fits comparing labels. No calibration claim."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0, str(Path(sys.argv[1])))
import _mediation_static_law as source
from cleverly.estimators.mediation import MediationTMLE
from cleverly.inference.results import ratio_contrast, smooth_contrast

seed = 440062
for name in ("S0", "S"):
    law = source.LAWS[name]
    data = source.mediation_data(law, law.draw(source.N, seed))
    print("input", name, data.n, "Z", data.has_confounder, "expect S has measured ratios, S0 has none")
    values = {}
    for fn in (("natural", "interventional") if name == "S0" else ("interventional",)):
        fit = MediationTMLE(functional=fn, scale="ratio", cross_fit=True,
                            n_folds=source.N_FOLDS, g_bounds=source.BOUND, random_state=seed,
                            **source.learners(law, "truth")).fit(data)
        for key, e in fit.items():
            print(fn, key, e.psi, e.std_error, e.ci, e.support.label, e.support.row,
                  e.support.reason, e.inference)
        keys = ("nde_rr", "nie_rr", "nte_rr") if fn == "natural" else ("ide_rr", "iie_rr", "ite_rr")
        values[fn] = np.array([[fit[k].psi, fit[k].std_error, *fit[k].ci] for k in keys])
        a, b = "ey_med[a=1,m=1]", "ey_med[a=0,m=0]"
        print(fn, "expect OR experimental", fit.ratio(a, b, kind="or").support.label)
        for tag, e in (
            ("method", fit.ratio(a, b)),
            ("helper", ratio_contrast(fit.estimates, a, b, n=fit.n, name="compare")),
            ("smooth", smooth_contrast(fit.estimates, lambda p: p[0]/p[1], [a,b],
                                        scale="ratio", n=fit.n)),
        ):
            print(fn, tag, "total ratio", e.support.label, e.psi, e.ci, e.support.reason)
    if name == "S0":
        nat, inter = values["natural"], values["interventional"]
        print("max absolute numeric gap expected 0", np.max(np.abs(nat-inter)),
              "mutation above 1e-5", np.max(np.abs(nat-inter[::-1])) > 1e-5)
